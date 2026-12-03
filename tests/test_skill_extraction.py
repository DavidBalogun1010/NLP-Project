from django.test import SimpleTestCase

from screening.evidence_extraction import extract_job_evidence


class FakeJob:
    required_skills = "Microsoft Excel\nC++"
    preferred_skills = "Python"
    qualifications = "Bachelor of Science"
    experience_criteria = "customer service experience"
    eligibility_rules = "work authorization"


class SkillEvidenceTests(SimpleTestCase):
    def test_extracts_explicit_skills_aliases_and_snippets(self):
        evidence = extract_job_evidence(
            "Experience includes MS Excel and C++ projects with customer service experience.",
            FakeJob(),
        )
        by_criterion = {item.criterion: item for item in evidence}

        self.assertEqual(by_criterion["Microsoft Excel"].status, "found")
        self.assertEqual(by_criterion["Microsoft Excel"].matched_phrase, "MS Excel")
        self.assertIn("MS Excel", by_criterion["Microsoft Excel"].snippet)
        self.assertEqual(by_criterion["C++"].status, "found")
        self.assertEqual(by_criterion["customer service experience"].status, "found")

    def test_qualification_alias_is_explicit(self):
        evidence = extract_job_evidence("B.Sc. in Mathematics.", FakeJob())
        qualification = next(item for item in evidence if item.category == "qualification")

        self.assertEqual(qualification.status, "found")
        self.assertEqual(qualification.matched_phrase, "B.Sc.")

    def test_aliases_of_one_criterion_are_counted_once(self):
        class AliasJob:
            required_skills = "Microsoft Excel\nMS Excel"
            preferred_skills = ""
            qualifications = ""
            experience_criteria = ""
            eligibility_rules = ""

        evidence = extract_job_evidence("MS Excel", AliasJob())

        self.assertEqual(len(evidence), 1)
        self.assertEqual(evidence[0].criterion, "Microsoft Excel")
        self.assertEqual(evidence[0].status, "found")

    def test_rejects_false_positive_substrings(self):
        evidence = extract_job_evidence("The profile mentions Excelled work and C++11.", FakeJob())
        by_criterion = {item.criterion: item for item in evidence}

        self.assertEqual(by_criterion["Microsoft Excel"].status, "not_found")
        self.assertEqual(by_criterion["C++"].status, "not_found")

    def test_labeled_personal_details_do_not_create_skill_evidence(self):
        evidence = extract_job_evidence("Name: Python\nAge: Python\nNo relevant criteria listed.", FakeJob())
        python = next(item for item in evidence if item.criterion == "Python")

        self.assertEqual(python.status, "not_found")

    def test_absent_evidence_is_not_found_and_repeated_mentions_are_deduplicated(self):
        class PythonOnlyJob:
            required_skills = "Python\nPython"
            preferred_skills = ""
            qualifications = ""
            experience_criteria = ""
            eligibility_rules = ""

        job = PythonOnlyJob()
        evidence = extract_job_evidence("Python, Python, Python.", job)

        self.assertEqual(len(evidence), 1)
        self.assertEqual(evidence[0].status, "found")
        self.assertEqual(evidence[0].matched_phrase.casefold(), "python")

        missing = extract_job_evidence("No listed technical experience.", FakeJob())
        self.assertTrue(any(item.status == "not_found" for item in missing))

    def test_snippets_are_bounded(self):
        long_text = "x " * 500 + "Python" + " y" * 500
        evidence = extract_job_evidence(long_text, FakeJob())
        python = next(item for item in evidence if item.criterion == "Python")

        self.assertLessEqual(len(python.snippet), 200)
        self.assertIn("Python", python.snippet)