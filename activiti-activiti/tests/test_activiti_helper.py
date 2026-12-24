import sys
import unittest
from unittest.mock import patch, MagicMock
import requests

sys.path.insert(0, 'scripts')
import activiti_helper


class TestActivitiHelper(unittest.TestCase):
    def test_sanitize_id(self):
        self.assertEqual(activiti_helper.sanitize_id("Start Event"), "Start_Event")
        self.assertEqual(activiti_helper.sanitize_id("123 Task"), "node_123_Task")
        self.assertEqual(activiti_helper.sanitize_id("Approved?"), "Approved")

    def test_generate_diagram_source_mermaid(self):
        desc = "Start -> Submit Application (user task) -> Approval Gateway -> [Approved] Process Payment -> End"
        source = activiti_helper.generate_diagram_source(desc, diagram_format="mermaid")
        self.assertIn("graph TD", source)
        self.assertIn('Start(("Start"))', source)
        self.assertIn('Approval_Gateway{"Approval Gateway"}', source)
        self.assertIn("-->|Approved| Process_Payment", source)
        self.assertIn('End(("End"))', source)

    def test_generate_diagram_source_plantuml(self):
        desc = "Start -> Review Task -> End"
        source = activiti_helper.generate_diagram_source(desc, diagram_format="plantuml")
        self.assertTrue(source.startswith("@startuml"))
        self.assertTrue(source.endswith("@enduml"))
        self.assertIn('"Start" --> "Review Task"', source)

    def test_generate_diagram_source_list(self):
        desc = "Start Process\nReview Form\nApprove Request\nEnd Process"
        source = activiti_helper.generate_diagram_source(desc, diagram_format="mermaid")
        self.assertIn("graph TD", source)
        self.assertIn("Start_Process --> Review_Form", source)

    def test_generate_diagram_source_invalid_format(self):
        with self.assertRaises(ValueError):
            activiti_helper.generate_diagram_source("Start -> End", diagram_format="invalid_fmt")

    def test_generate_diagram_source_empty(self):
        with self.assertRaises(ValueError):
            activiti_helper.generate_diagram_source("")

    @patch("requests.post")
    def test_render_diagram_success(self, mock_post):
        mock_response = MagicMock()
        mock_response.content = b"<svg>test diagram</svg>"
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        diagram_code = "graph TD\n    A --> B"
        result = activiti_helper.render_diagram(diagram_code, diagram_format="mermaid", output_format="svg")
        
        self.assertEqual(result, b"<svg>test diagram</svg>")
        mock_post.assert_called_once_with(
            "https://kroki.io/mermaid/svg",
            data=diagram_code.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            timeout=10
        )

    @patch("requests.post")
    def test_render_diagram_http_error(self, mock_post):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("400 Bad Request")
        mock_post.return_value = mock_response

        with self.assertRaises(requests.exceptions.HTTPError):
            activiti_helper.render_diagram("invalid syntax", diagram_format="mermaid")

    def test_render_diagram_empty_source(self):
        with self.assertRaises(ValueError):
            activiti_helper.render_diagram("")


if __name__ == "__main__":
    unittest.main()
