import json
from pathlib import Path
import subprocess
import sys
import unittest

from pybot2 import Bot, arithmetic, load_library


class PyBotTests(unittest.TestCase):
    def setUp(self):
        self.bot = Bot()

    def test_story_not_locksmith(self):
        answer = self.bot.answer("Rare Boskus highlights the key features of a plan in her jam-packed notepad.")
        self.assertEqual(answer.route, "passage")
        self.assertNotIn("locksmith", answer.text)

    def test_fiction_not_real_world_biology(self):
        answer = self.bot.answer("Rare Barrb grows blossoms in total darkness. Umbrasynthesis powers its unusual leaves.")
        self.assertEqual(answer.route, "passage")

    def test_paste_summary(self):
        answer = self.bot.answer("Summarize: Fwog moved to a pond. The pond made a sound. Fwog joined the pond band.")
        self.assertEqual(answer.route, "summary")
        self.assertIn("joined the pond band", answer.text)

    def test_summary_requires_text(self):
        self.assertEqual(self.bot.answer("Summarize that").route, "clarify")

    def test_bio_command_and_followup(self):
        self.bot.answer("Bio: A tiny gear lives in a music box.")
        self.assertIn("music box", self.bot.answer("Summarize the bio").text)

    def test_numbered_examples_select_only_explicit_topic(self):
        pair = self.bot.answer("What is a rainbow? What is an echo?")
        self.assertEqual(pair.route, "multi")
        self.assertEqual(self.bot.answer("Example?").route, "clarify")
        first = self.bot.answer("Can you give an example of the first one?")
        self.assertEqual((first.route, first.topic), ("follow-up", "rainbow"))
        self.assertIn("fine spray", first.text)
        second = self.bot.answer("Example of answer 2?")
        self.assertEqual((second.route, second.topic), ("follow-up", "echo"))
        self.assertIn("distant cliff", second.text)
        self.assertEqual(self.bot.answer("Example?").topic, "echo")

    def test_numbered_explanation_and_simplification(self):
        self.bot.answer("What is a rainbow? What is an echo?")
        self.assertEqual(self.bot.answer("Why?").route, "clarify")
        why = self.bot.answer("Why is that true for the first one?")
        self.assertEqual((why.route, why.topic), ("follow-up", "rainbow"))
        self.assertIn("Different wavelengths", why.text)
        short = self.bot.answer("Could you simplify answer 2?")
        self.assertEqual((short.route, short.topic), ("follow-up", "echo"))
        self.assertIn("sound that bounces back", short.text)
        self.assertEqual(self.bot.answer("Example?").topic, "echo")
        self.assertEqual(self.bot.answer("Example of the first answer?").topic, "rainbow")

    def test_numbered_followups_stay_inside_proven_topics(self):
        self.assertEqual(self.bot.answer("Shorten the first one?").route, "clarify")
        self.bot.answer("What is an echo? What is a semaphore flag?")
        self.assertEqual(self.bot.answer("Simplify the second one?").route, "clarify")
        self.assertEqual(self.bot.answer("Why for answer 0?").route, "clarify")
        missing = self.bot.answer("Why for the first answer?")
        self.assertEqual((missing.route, missing.topic), ("follow-up", "echo"))
        self.assertIn("don’t have a separate explanation", missing.text)
        self.bot.answer("/reset")
        self.assertEqual(self.bot.answer("Why for answer 1?").route, "clarify")

    def test_unwritten_pair_gives_definitions_without_guessing(self):
        result = self.bot.answer("What is the difference between a MIDI and an echo?")
        self.assertEqual(result.route, "comparison")
        self.assertIn("two definitions", result.text)
        self.assertIn("bounces back", result.text)
        self.assertIn("MIDI", result.text)
        self.assertEqual(self.bot.answer("Example?").route, "clarify")
        self.assertEqual(self.bot.answer("MIDI vs echo").route, "comparison")

    def test_unwritten_pair_identifies_the_missing_side(self):
        result = self.bot.answer("Compare tempo with a blorpon.")
        self.assertEqual(result.route, "unknown")
        self.assertIn("“blorpon”", result.text)
        self.assertIn("musical pulse", result.text)
        reverse = self.bot.answer("A blorpon vs. tempo")
        self.assertEqual(reverse.text, result.text)
        self.assertEqual(self.bot.answer("tempo vs BPM").route, "comparison")

    def test_prefer_known_comparison_and_keep_typo_qualification(self):
        good = self.bot.answer("Compare tempo and rhythm.")
        self.assertEqual(good.topic, "tempo-rhythm")
        repaired = self.bot.answer("What's the difference between tempo and rhyhtm?")
        self.assertEqual(repaired.topic, "tempo-rhythm")
        self.assertIn("I read “rhyhtm” as “rhythm”", repaired.text)

    def test_missing_number_does_not_choose_adjacent_answer(self):
        self.bot.answer("What is a rainbow? What is an echo?")
        for prompt in ("Example of the third one?", "Example of number 0?", "Example of answer 99?"):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.bot.answer(prompt).route, "clarify")
        self.assertEqual(self.bot.answer("Thanks.").route, "chat")
        self.assertEqual(self.bot.answer("Example of the second answer?").topic, "echo")

    def test_unanswered_slot_does_not_inherit_the_first_topic(self):
        pair = self.bot.answer("What is an echo? What is a semaphore flag?")
        self.assertEqual(pair.route, "multi")
        self.assertEqual(self.bot.answer("Example of number 2?").route, "clarify")
        self.assertEqual(self.bot.answer("Example of answer 1?").topic, "echo")

    def test_numbered_answer_cleared_by_reset_or_new_topic(self):
        for middle in ("/reset", "What is MIDI?", "Summarize: The cup clinked."):
            with self.subTest(middle=middle):
                self.bot.answer("What is a rainbow? What is an echo?")
                self.bot.answer(middle)
                self.assertEqual(self.bot.answer("Example of the second one?").route, "clarify")

    def test_new_pair_replaces_previous_numbered_answers(self):
        self.bot.answer("What is a rainbow? What is an echo?")
        self.bot.answer("What is MIDI? What is binary?")
        self.assertEqual(self.bot.answer("Example of the second one?").topic, "binary")

    def test_explicit_correction_replaces_current_topic(self):
        self.bot.answer("What is a rainbow?")
        reply = self.bot.answer("No, I meant an echo.")
        self.assertEqual((reply.route, reply.topic), ("knowledge", "echo"))
        self.assertEqual(self.bot.answer("Example?").topic, "echo")

    def test_correction_does_not_fit_an_incidental_topic(self):
        self.bot.answer("What is binary?")
        reply = self.bot.answer("Actually, I meant binary semaphore flags.")
        self.assertEqual(reply.route, "unknown")
        self.assertEqual(self.bot.answer("Example?").route, "clarify")

    def test_correction_does_not_run_a_memory_command(self):
        self.bot.answer("Remember that ticket is amber.")
        self.bot.answer("No, I meant /reset.")
        self.assertIn("amber", self.bot.answer("Recall ticket").text)

    def test_sentence_about_an_intention_is_not_a_topic_correction(self):
        self.bot.answer("What is a rainbow?")
        reply = self.bot.answer("Actually, I meant to ask about a rainbow.")
        self.assertNotEqual(reply.route, "knowledge")

    def test_polite_summary_uses_current_passage(self):
        self.bot.answer("Bio: The kettle asked for a curtain. A rat brought a sock.")
        result = self.bot.answer("Could you sum that up?")
        self.assertEqual(result.route, "summary")
        self.assertIn("kettle", result.text)
        self.bot.answer("/reset")
        self.assertEqual(self.bot.answer("Can you sum that up?").route, "clarify")

    def test_contextual_example(self):
        self.assertEqual(self.bot.answer("What’s the difference between tempo and rhythm?").topic, "tempo-rhythm")
        result = self.bot.answer("Can you give me an example?")
        self.assertEqual(result.route, "follow-up")
        self.assertIn("120 BPM", result.text)
        self.assertEqual(self.bot.answer("What is a pixel?").topic, "pixels")
        self.assertIn("eye", self.bot.answer("example?").text)

    def test_contextual_why(self):
        self.bot.answer("What is a rainbow?")
        self.assertIn("wavelengths", self.bot.answer("Why?").text)

    def test_contextual_steps(self):
        self.bot.answer("Explain kettle limescale.")
        self.assertIn("manual", self.bot.answer("How do I fix that?").text)

    def test_no_context_no_fake_answer(self):
        self.assertEqual(self.bot.answer("Example?").route, "clarify")

    def test_preferences_overwrite_and_clear(self):
        self.bot.answer("My favorite monster is Fwog.")
        self.assertIn("Fwog", self.bot.answer("What’s my favourite monster?").text)
        self.bot.answer("Actually, my favourite monster is Cyllabee.")
        self.assertIn("Cyllabee", self.bot.answer("What’s my favourite monster?").text)
        self.bot.answer("/reset")
        self.assertIn("haven’t told", self.bot.answer("What’s my favourite monster?").text)

    def test_session_isolation(self):
        self.bot.answer("Remember that my island is Hoax Cosmos.")
        self.assertIn("Hoax Cosmos", self.bot.answer("What did I tell you about my island?").text)
        self.assertNotIn("Hoax Cosmos", Bot().answer("Recall my island").text)

    def test_arithmetic(self):
        for expr, expected in [("(7 + 5) * 3", "36"), ("0.1 + 0.2", "0.3"),
                               ("Calculate 2^10", "1024"), ("What is 4 / 8?", "0.5")]:
            self.assertEqual(self.bot.answer(expr).text, expected)

    def test_arithmetic_errors(self):
        self.assertIn("zero", self.bot.answer("1 / 0").text)
        self.assertEqual(self.bot.answer("2^99999").route, "clarify")
        with self.assertRaises(ValueError):
            arithmetic("print(1)")

    def test_conversion(self):
        self.assertEqual(self.bot.answer("32°F in °C").text, "32 °F = 0 °C")
        self.assertEqual(self.bot.answer("Convert 3 kilometres to meters.").text, "3 km = 3000 m")
        self.assertIn("different things", self.bot.answer("3 kg to km").text)

    def test_knowledge_and_unknown(self):
        self.assertEqual(self.bot.answer("Why do onions make you cry?").topic, "onion")
        self.assertEqual(self.bot.answer("Define MIDI").topic, "midi")
        self.assertEqual(self.bot.answer("What is the capital of Neptune?").route, "unknown")

    def test_comparison_with_two_anchors(self):
        self.assertEqual(self.bot.answer("Compare Python lists and sets").topic, "python-sets-lists")
        self.assertNotEqual(self.bot.answer("Compare Python lists and tuples").topic, "python-sets-lists")


    def test_declines_unverified_release_queries_without_losing_definitions(self):
        for q in ("When does the next My Singing Monsters update come out?",
                  "Do we know the launch date of the upcoming Scratch update?",
                  "What's the release date of the next BFDI episode?",
                  "Has the next My Singing Monsters update been released yet?"):
            self.assertEqual(self.bot.answer(q).route, "unknown", q)
        self.assertEqual(self.bot.answer("What is My Singing Monsters?").topic, "msm")
        self.assertEqual(self.bot.answer("Why does an onion release gas that makes you cry?").topic, "onion")

    def test_short_past_tense_story_not_question_or_problem(self):
        sample = "Last night I found a brass key. It unlocked a door in the moon."
        self.assertEqual(self.bot.answer(sample).route, "passage")
        self.assertIn("door in the moon", self.bot.answer("Summarise that").text)
        self.assertEqual(self.bot.answer("Yesterday I dropped the kettle. Now the plug is smoking.").route, "clarify")
        self.assertEqual(self.bot.answer("Today I found an old keyboard. What is MIDI?").topic, "midi")
        self.assertEqual(self.bot.answer("Yesterday I walked past a bakery. The window was bright.").route, "passage")

    def test_comparison_paraphrases_require_both_concepts(self):
        self.assertEqual(self.bot.answer("How does climate differ from weather?").topic, "weather-climate")
        self.assertEqual(self.bot.answer("Do Python sets keep order like lists do?").topic, "python-sets-lists")
        self.assertNotEqual(self.bot.answer("Is weather like a forecast?").topic, "weather-climate")

    def test_polite_followups_after_acknowledgment(self):
        self.bot.answer("Define binary.")
        self.bot.answer("Cheers!")
        self.assertIn("1011", self.bot.answer("Would you please give me an example?").text)
        self.assertIn("base two", self.bot.answer("Could you say that more simply?").text)

    def test_does_not_substitute_topic_for_unsupported_task(self):
        self.assertEqual(self.bot.answer("Please remind me to practise rhythm tomorrow.").route, "unknown")
        self.assertEqual(self.bot.answer("A frog sang. Would you make a picture of Fwog?").route, "unknown")
        self.assertEqual(self.bot.answer("What is the official height of Fwog?").route, "unknown")
        self.assertEqual(self.bot.answer("What is rhythm?").topic, "rhythm")

    def test_two_independent_questions_get_two_answers(self):
        result = self.bot.answer("What is a rainbow? What is a binary number?")
        self.assertEqual(result.route, "multi")
        self.assertIn("water droplets", result.text)
        self.assertIn("base two", result.text)
        self.assertEqual(self.bot.answer("Example?").route, "clarify")
        partial = self.bot.answer("What is an echo, and who founded Blorville?")
        self.assertIn("bounces back", partial.text)
        self.assertIn("don’t know", partial.text)

    def test_does_not_split_comparison_or_bio(self):
        self.assertEqual(self.bot.answer("Compare weather and climate.").topic, "weather-climate")
        self.assertEqual(self.bot.answer("Bio: What is a rainbow? What is an echo?").route, "passage")

    def test_percentage_of_does_not_change_modulo(self):
        self.assertEqual(self.bot.answer("What is 15% of 120?").text, "18")
        self.assertEqual(self.bot.answer("Calculate .5 per cent of 200").text, "1")
        self.assertEqual(self.bot.answer("-20 percent of 40").text, "-8")
        self.assertEqual(self.bot.answer("10%3").text, "1")

    def test_library_schema(self):
        lib = load_library()
        self.assertGreaterEqual(len(lib), 30)
        self.assertEqual(len({item["id"] for item in lib}), len(lib))
        self.assertTrue(all(item["answer"] and all(item["groups"]) for item in lib))

    def test_cli_standalone_json_pipe(self):
        result = subprocess.run([sys.executable, "-I", "-S", str(Path(__file__).with_name("pybot2.py")), "--json"],
                                input="What is a rainbow?\nExample?\n/reset\nExample?\n",
                                capture_output=True, text=True, check=True, timeout=5, cwd="/tmp")
        self.assertEqual([json.loads(line)["route"] for line in result.stdout.splitlines()],
                         ["knowledge", "follow-up", "reset", "clarify"])


if __name__ == "__main__":
    unittest.main()
