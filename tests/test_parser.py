
import unittest
import tempfile
from pathlib import Path

from src.parser import parse_instance
from src.graph import Arc, TriggerRelation, Graph


class TestParser(unittest.TestCase):

    def setUp(self):
        # Simplified legacy format: 3 fields.
        self.instance_content = (
            "3 3 1\n"
            "0 0 1 10\n"
            "1 1 2 15\n"
            "2 2 0 20\n"
            "0 1 5\n"
        )

        # Previous transitional format: 7 fields.
        self.transitional_instance_content = (
            "3 3 1\n"
            "0 0 1 10\n"
            "1 1 2 15\n"
            "2 2 0 20\n"
            "42 0 1 1 1 2 5\n"
        )

        # Official MESS 2024 format: 8 fields.
        self.official_instance_content = (
            "3 3 1\n"
            "0 0 1 10\n"
            "1 1 2 15\n"
            "2 2 0 20\n"
            "42 0 0 1 1 1 2 5\n"
        )

    def create_temp_file(self, content):
        temp_file = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".txt",
            delete=False
        )

        temp_file.write(content)
        temp_file.close()

        self.addCleanup(
            Path(temp_file.name).unlink,
            missing_ok=True
        )

        return temp_file.name

    def test_parse_valid_instance(self):
        file_path = self.create_temp_file(
            self.instance_content
        )

        graph = parse_instance(file_path)

        self.assertIsInstance(graph, Graph)
        self.assertEqual(graph.num_nodes, 3)
        self.assertEqual(len(graph.arcs), 3)
        self.assertEqual(len(graph.relations), 1)

    def test_parse_arc_data(self):
        file_path = self.create_temp_file(
            self.instance_content
        )

        graph = parse_instance(file_path)

        self.assertEqual(
            graph.arcs[0],
            Arc(id=0, tail=0, head=1, cost=10.0)
        )

    def test_parse_trigger_relation_legacy_format(self):
        file_path = self.create_temp_file(
            self.instance_content
        )

        graph = parse_instance(file_path)

        self.assertEqual(
            graph.relations[0],
            TriggerRelation(
                id=0,
                trigger_arc_id=0,
                target_arc_id=1,
                new_cost=5.0
            )
        )

    def test_parse_transitional_relation_format(self):
        file_path = self.create_temp_file(
            self.transitional_instance_content
        )

        graph = parse_instance(file_path)

        relation = graph.relations[0]

        self.assertEqual(relation.id, 42)
        self.assertEqual(relation.trigger_arc_id, 0)
        self.assertEqual(relation.target_arc_id, 1)
        self.assertEqual(relation.new_cost, 5.0)

        self.assertEqual(relation.trigger_from, 0)
        self.assertEqual(relation.trigger_to, 1)
        self.assertEqual(relation.target_from, 1)
        self.assertEqual(relation.target_to, 2)

    def test_parse_official_eight_field_format(self):
        file_path = self.create_temp_file(
            self.official_instance_content
        )

        graph = parse_instance(file_path)

        relation = graph.relations[0]

        self.assertEqual(relation.id, 42)
        self.assertEqual(relation.trigger_arc_id, 0)
        self.assertEqual(relation.target_arc_id, 1)
        self.assertEqual(relation.new_cost, 5.0)

        self.assertEqual(relation.trigger_from, 0)
        self.assertEqual(relation.trigger_to, 1)
        self.assertEqual(relation.target_from, 1)
        self.assertEqual(relation.target_to, 2)

    def test_official_format_uses_explicit_trigger_arc_id(self):
        # Two arcs have the same endpoints.
        # The official format identifies the trigger by its ID.
        content = (
            "3 4 1\n"
            "0 0 1 10\n"
            "1 0 1 12\n"
            "2 1 2 15\n"
            "3 2 0 20\n"
            "7 1 0 1 2 1 2 5\n"
        )

        file_path = self.create_temp_file(content)

        graph = parse_instance(file_path)

        relation = graph.relations[0]

        self.assertEqual(relation.trigger_arc_id, 1)
        self.assertEqual(relation.target_arc_id, 2)

    def test_official_format_rejects_missing_trigger(self):
        invalid_content = (
            "3 3 1\n"
            "0 0 1 10\n"
            "1 1 2 15\n"
            "2 2 0 20\n"
            "42 99 0 1 1 1 2 5\n"
        )

        file_path = self.create_temp_file(
            invalid_content
        )

        with self.assertRaises(ValueError):
            parse_instance(file_path)

    def test_official_format_rejects_missing_target(self):
        invalid_content = (
            "3 3 1\n"
            "0 0 1 10\n"
            "1 1 2 15\n"
            "2 2 0 20\n"
            "42 0 0 1 99 1 2 5\n"
        )

        file_path = self.create_temp_file(
            invalid_content
        )

        with self.assertRaises(ValueError):
            parse_instance(file_path)

    def test_empty_file(self):
        file_path = self.create_temp_file("")

        with self.assertRaises(ValueError):
            parse_instance(file_path)

    def test_invalid_header(self):
        file_path = self.create_temp_file(
            "invalid header\n"
        )

        with self.assertRaises(ValueError):
            parse_instance(file_path)

    def test_missing_lines(self):
        file_path = self.create_temp_file(
            "3 3 1\n"
            "0 0 1 10\n"
        )

        with self.assertRaises(ValueError):
            parse_instance(file_path)

    def test_nonexistent_file(self):
        with self.assertRaises(FileNotFoundError):
            parse_instance("nonexistent_instance.txt")


if __name__ == "__main__":
    unittest.main()
