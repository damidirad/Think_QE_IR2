import math
import json
import tempfile
import unittest
from argparse import ArgumentParser
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np

from adathinkqe import AdaptiveStopping, EvidenceEmbeddings, FlatPassageIndex, LexicalCorpus


def make_policy(method, threshold, encoder=None):
    args = SimpleNamespace(early_stopping=method, stopping_threshold=threshold,
                           num_interaction=3, embedding_model="test-qwen")
    search = SimpleNamespace(searcher=SimpleNamespace(index_dir="index"))
    with patch("adathinkqe.LocalQwenEncoder", return_value=encoder):
        return AdaptiveStopping(args, search)


class AdaptiveStoppingTests(unittest.TestCase):
    def test_jaccard_uses_consecutive_top_ten_sets(self):
        policy = make_policy("ranking-convergence", 0.8)
        original = list(range(12))
        round_one = list(range(9)) + [100, 101, 102]
        round_two = list(reversed(round_one[:10])) + [103, 104]
        self.assertEqual(policy.evaluate(0, {"q": original}, {}, {}, None), {})
        first = policy.evaluate(1, {"q": round_one}, {}, {}, None)["q"]
        self.assertAlmostEqual(first["score"], 9 / 11)
        self.assertEqual(first["stop_reason"], "ranking-convergence")
        # At a stricter threshold, the first checkpoint continues and the next converges.
        policy = make_policy("ranking-convergence", 0.9)
        policy.evaluate(0, {"q": original}, {}, {}, None)
        self.assertIsNone(policy.evaluate(1, {"q": round_one}, {}, {}, None)["q"]["stop_reason"])
        second = policy.evaluate(2, {"q": round_two}, {}, {}, None)["q"]
        self.assertEqual(second, {"score": 1.0, "stop_reason": "ranking-convergence"})

    def test_semantic_scores_only_unseen_documents_against_all_history(self):
        vectors = {"old": [9, 0, 0], "different": [0, 4, 0], "copy": [0, 8, 0],
                   "new": [0, 0, 6], "another-copy": [2, 0, 0]}
        encoder = Mock()
        encoder.encode.side_effect = lambda texts: [vectors[docid] for docid in texts]
        policy = make_policy("semantic-novelty", 0.15, encoder)
        load = lambda docid: docid
        policy.evaluate(0, {"q": ["old", "different"]}, {}, {}, load)
        encoder.encode.assert_not_called()
        first = policy.evaluate(1, {"q": ["old", "copy", "new"]}, {}, {}, load)["q"]
        self.assertEqual(first, {"score": 0.5, "stop_reason": None})
        second = policy.evaluate(2, {"q": ["another-copy", "different", "new"]}, {}, {}, load)["q"]
        self.assertEqual(second, {"score": 0.0, "stop_reason": "semantic-novelty"})
        encoder.encode.assert_called_with(["another-copy"])
        self.assertEqual(encoder.encode.call_count, 2)

    def test_semantic_empty_history_repeated_results_and_round_cap(self):
        encoder = Mock()
        policy = make_policy("semantic-novelty", 0.15, encoder)
        policy.evaluate(0, {"a": [], "b": ["old"]}, {}, {}, None)
        result = policy.evaluate(1, {"a": ["new"], "b": ["old"]}, {}, {}, None)
        self.assertEqual(result["a"], {"score": None, "stop_reason": None})
        self.assertEqual(result["b"], {"score": 0.0, "stop_reason": "semantic-novelty"})
        self.assertEqual(policy.evaluate(3, {"a": ["later"]}, {}, {}, None)["a"],
                         {"score": None, "stop_reason": "round_limit"})
        encoder.encode.assert_not_called()

    def test_embeddings_reject_invalid_vectors(self):
        encoder = Mock()
        encoder.encode.return_value = [[0, 0]]
        with self.assertRaisesRegex(ValueError, "invalid vector"):
            EvidenceEmbeddings(encoder).load({"a"}, lambda docid: docid)

    def test_prebuilt_semantic_policy_uses_passage_ids_and_no_encoder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docid").write_text("first passage\nnear duplicate\nunrelated\n")
            matrix = np.array([[1, 0], [2, 0], [0, 3]], dtype="<f4")
            header = FlatPassageIndex.HEADER.pack(b"IxFI", 2, 3, True, 0, matrix.size)
            (root / "index").write_bytes(header + matrix.tobytes())
            (root / "source.json").write_text(json.dumps({"model": "published-encoder"}))
            parser = ArgumentParser()
            AdaptiveStopping.add_arguments(parser)
            args = parser.parse_args(["--early-stopping", "semantic-novelty", "--embedding-index", tmp])
            args.generation_model = "local-generator"
            args.num_interaction = 3
            args.hits = 10
            AdaptiveStopping.validate(parser, args)
            self.assertEqual(args.embedding_model, "published-encoder")
            with patch("adathinkqe.LocalQwenEncoder") as encoder:
                policy = AdaptiveStopping(args, None)
            encoder.assert_not_called()
            policy.evaluate(0, {"q": ["first_passage"]}, {}, {}, None)
            result = policy.evaluate(1, {"q": ["near_duplicate"]}, {}, {}, None)
            self.assertEqual(result["q"], {"score": 0.0, "stop_reason": "semantic-novelty"})
            with self.assertRaisesRegex(ValueError, "No prebuilt embedding for passage ID"):
                policy.evaluate(2, {"q": ["missing"]}, {}, {}, None)

    @patch("adathinkqe.LexicalCorpus")
    def test_lexical_gain_counts_unique_indexed_terms_and_accumulates_history(self, corpus):
        corpus.return_value.vocabulary.side_effect = lambda text: set(text.lower().split())
        corpus.return_value.idf.side_effect = {"common": 1, "rare": 3, "oov": 0}.__getitem__
        policy = make_policy("lexical-information-gain", 0.1)
        policy.evaluate(0, {"q": []}, {"q": "Common"}, {}, None)
        first = policy.evaluate(1, {"q": []}, {}, {"q": ["common rare rare", "oov rare"]}, None)["q"]
        self.assertEqual(first, {"score": 0.75, "stop_reason": None})
        second = policy.evaluate(2, {"q": []}, {}, {"q": ["rare oov"]}, None)["q"]
        self.assertEqual(second, {"score": 0.0, "stop_reason": "lexical-information-gain"})

    def test_bm25_idf_uses_analyzed_contents_terms_and_zero_for_absent_terms(self):
        corpus = LexicalCorpus.__new__(LexicalCorpus)
        corpus.index = Mock()
        corpus.index.reader.docFreq.side_effect = [9, 0]
        corpus.term = Mock(side_effect=lambda field, term: (field, term))
        corpus.document_count = 100
        self.assertAlmostEqual(corpus.idf("stem"), math.log1p((100 - 9 + 0.5) / (9 + 0.5)))
        corpus.index.reader.docFreq.assert_called_once_with(("contents", "stem"))
        self.assertEqual(corpus.idf("oov"), 0.0)


if __name__ == "__main__":
    unittest.main()
