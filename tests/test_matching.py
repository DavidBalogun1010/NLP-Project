from django.test import SimpleTestCase

from screening.matching import technical_tokenizer, tfidf_cosine_scores


class TfidfMatchingTests(SimpleTestCase):
    def test_identical_document_has_full_similarity(self):
        scores = tfidf_cosine_scores(
            "Python data analysis",
            {1: "Python data analysis"},
        )

        self.assertAlmostEqual(scores[1], 100.0)

    def test_unrelated_document_has_zero_similarity(self):
        scores = tfidf_cosine_scores(
            "Python data analysis",
            {1: "Cooking recipes and garden plants"},
        )

        self.assertEqual(scores[1], 0.0)

    def test_irrelevant_personal_details_do_not_change_similarity(self):
        original = tfidf_cosine_scores(
            "Python data analyst",
            {1: "data analyst experience"},
        )
        with_irrelevant_details = tfidf_cosine_scores(
            "Python data analyst",
            {1: "data analyst experience\nName: Python\nAddress: Python Data Road"},
        )

        self.assertEqual(original, with_irrelevant_details)

    def test_empty_job_and_candidate_documents_are_handled(self):
        self.assertEqual(tfidf_cosine_scores("", {1: "Python"}), {1: None})
        scores = tfidf_cosine_scores("Python data", {1: ""})
        self.assertEqual(scores[1], 0.0)

    def test_technical_punctuation_is_preserved_as_tokens(self):
        tokens = technical_tokenizer("C++ .NET Power BI CI/CD SQL Server 2019")

        self.assertIn("C++", tokens)
        self.assertIn(".NET", tokens)
        self.assertIn("CI/CD", tokens)
        self.assertIn("2019", tokens)