import sqlite3
import unittest

import audit_authenticity as aa


class AuditAuthenticityTest(unittest.TestCase):
    def test_audit_runs_on_minimal_db(self):
        db = sqlite3.connect(':memory:')
        db.executescript(
            """
            CREATE TABLE people (id INTEGER PRIMARY KEY, review_status TEXT, sex TEXT);
            CREATE TABLE names (id INTEGER PRIMARY KEY, person_id INTEGER, kind TEXT);
            CREATE TABLE name_forms (id INTEGER PRIMARY KEY, name_id INTEGER, language_tag TEXT, text TEXT);
            CREATE TABLE facts (id INTEGER PRIMARY KEY, person_id INTEGER, fact_kind TEXT, original_text TEXT, recorded_date TEXT, place_id INTEGER, review_status TEXT);
            CREATE TABLE relationships (id INTEGER PRIMARY KEY, person_id INTEGER, related_person_id INTEGER, relationship_type TEXT, relationship_basis TEXT, original_label TEXT, review_status TEXT);
            INSERT INTO people VALUES (1, 'real', 'male'), (2, 'real', 'male'), (3, 'real', 'female');
            INSERT INTO names VALUES (1, 1, 'source_appearance'), (2, 2, 'source_appearance'), (3, 3, 'source_appearance');
            INSERT INTO name_forms VALUES (1, 1, 'ko-Hani', '甲乙丙'), (2, 2, 'ko-Hani', '丁'), (3, 3, 'ko-Hani', '虛構氏');
            INSERT INTO facts VALUES
              (1, 1, 'generation', '1', NULL, NULL, 'editor_rule_reviewed'),
              (2, 2, 'generation', '2', NULL, NULL, 'editor_rule_reviewed'),
              (3, 3, 'generation', '2', NULL, NULL, 'editor_rule_reviewed'),
              (4, 2, 'exam', '高麗肅宗朝擢乙科', NULL, NULL, 'model_proposal'),
              (5, 2, 'burial', '墓某山有碑', NULL, 10, 'model_proposal'),
              (6, 3, 'clan_seat', '某郡', NULL, 20, 'editor_rule_reviewed');
            INSERT INTO relationships VALUES
              (1, 2, 1, 'parent', 'chart_geometry', '子', 'editor_rule_reviewed'),
              (2, 3, 2, 'spouse', 'printed_spouse_same_row', '配', 'editor_rule_reviewed');
            """
        )
        rep = aa.audit_db(db)
        self.assertEqual(rep['totals']['distinct_people'], 3)
        self.assertEqual(rep['totals']['agnatic_descendants'], 2)
        self.assertEqual(len(rep['c5_c9_exams']), 1)
        self.assertEqual(len(rep['c6_burials']['stele_and_marker_mentions']), 1)
        self.assertEqual(rep['c8_duplicates']['shared_exact_birth_dates'], [])


if __name__ == '__main__':
    unittest.main()
