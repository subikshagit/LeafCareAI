import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from utils.plant_copilot import (
    build_conversation_contents,
    get_copilot_response,
    transcribe_voice_message,
)


class PlantCopilotTests(unittest.TestCase):
    def test_build_conversation_contents_keeps_roles_and_image(self):
        contents = build_conversation_contents(
            [
                {
                    "role": "user",
                    "text": "What is wrong with this leaf?",
                    "image_bytes": b"image-data",
                    "mime_type": "image/png",
                },
                {"role": "assistant", "text": "It may be a fungal issue."},
            ]
        )

        self.assertEqual([item.role for item in contents], ["user", "model"])
        self.assertEqual(len(contents[0].parts), 2)
        self.assertEqual(contents[0].parts[1].inline_data.mime_type, "image/png")
        self.assertEqual(contents[0].parts[1].inline_data.data, b"image-data")

    @patch("utils.plant_copilot.get_gemini_model_name", return_value="test-model")
    @patch("utils.plant_copilot.get_gemini_client")
    def test_response_uses_history_and_system_instructions(
        self, get_client, get_model_name
    ):
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(
            text="Check the underside of the leaves."
        )
        get_client.return_value = client

        result = get_copilot_response(
            [
                {"role": "user", "text": "My tomato leaves have spots."},
                {"role": "assistant", "text": "Are the spots circular?"},
                {"role": "user", "text": "Yes, with yellow edges."},
            ]
        )

        self.assertEqual(result, "Check the underside of the leaves.")
        call = client.models.generate_content.call_args.kwargs
        self.assertEqual(call["model"], "test-model")
        self.assertEqual([item.role for item in call["contents"]], ["user", "model", "user"])
        self.assertIn("Never claim certainty", call["config"].system_instruction)

    @patch("utils.plant_copilot.get_gemini_model_name", return_value="test-model")
    @patch("utils.plant_copilot.get_gemini_client")
    def test_voice_transcription_returns_trimmed_transcript(
        self, get_client, get_model_name
    ):
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(
            text="  Why are my leaves yellow?  "
        )
        get_client.return_value = client

        transcript = transcribe_voice_message(b"audio-data", "audio/wav")

        self.assertEqual(transcript, "Why are my leaves yellow?")
        call = client.models.generate_content.call_args.kwargs
        self.assertEqual(call["model"], "test-model")
        self.assertEqual(call["contents"][1].inline_data.mime_type, "audio/wav")

    @patch("utils.plant_copilot.get_gemini_client", return_value=None)
    def test_missing_gemini_configuration_is_reported(self, get_client):
        with self.assertRaisesRegex(RuntimeError, "GEMINI_API_KEY"):
            get_copilot_response([{"role": "user", "text": "Help my plant."}])


if __name__ == "__main__":
    unittest.main()
