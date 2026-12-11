"""Unit tests for persona-panel-builder helper scripts."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "persona-panel-builder"
    / "scripts"
)


def load_module(name: str, filename: str):
    """Load a script module from skills/persona-panel-builder/scripts."""
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / filename)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


parse_google_form = load_module("parse_google_form", "parse_google_form.py")
validate_panel = load_module("validate_panel", "validate_panel.py")
export_results = load_module("export_results", "export_results.py")
fetch_social_pulse = load_module("fetch_social_pulse", "fetch_social_pulse.py")


class TestParseGoogleForm(unittest.TestCase):
    """Tests for Google Form HTML extraction and schema normalization."""

    def test_extract_and_parse_payload(self) -> None:
        mock_payload = [
            None,
            [
                "Survey intro text",
                [
                    [1, "Age group", None, 2, [[101, [["18-25"], ["26-35"]], 1]]],
                    [2, "Section Two", None, 8, None],
                    [3, "Pricing is fair", None, 5, [[102, [["1"], ["2"], ["3"], ["4"], ["5"]], 1, ["Low", "High"]]]],
                    [4, "Any comments?", None, 1, [[103, None, 0]]],
                ],
                None, None, None, None, None, None,
                "Mock Product Survey",
            ],
        ]
        html = f"<html><script>var FB_PUBLIC_LOAD_DATA_ = {json.dumps(mock_payload)};</script></html>"
        payload = parse_google_form.extract_fb_public_load_data(html)
        schema = parse_google_form.parse_form_payload(payload, source_url="https://example.com/form")

        self.assertEqual(schema["title"], "Mock Product Survey")
        self.assertEqual(len(schema["sections"]), 2)
        self.assertEqual(schema["sections"][0]["questions"][0]["type"], "radio")
        scale_q = schema["sections"][1]["questions"][0]
        self.assertEqual(scale_q["type"], "scale")
        self.assertEqual(scale_q["scale_min"], 1)
        self.assertEqual(scale_q["scale_max"], 5)
        self.assertEqual(scale_q["scale_labels"], {"1": "Low", "5": "High"})

    def test_missing_payload_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_google_form.extract_fb_public_load_data("<html><body>Login required</body></html>")

    def test_checkbox_and_dropdown_questions(self) -> None:
        mock_payload = [
            None,
            [
                "Preferences",
                [
                    [10, "Select channels", None, 4, [[201, [["Reddit"], ["YouTube"], ["X"]], 1]]],
                    [11, "Region", None, 3, [[202, [["North"], ["South"]], 0]]],
                ],
                None, None, None, None, None, None,
                "Channel Survey",
            ],
        ]
        html = f"<html><script>var FB_PUBLIC_LOAD_DATA_ = {json.dumps(mock_payload)};</script></html>"
        payload = parse_google_form.extract_fb_public_load_data(html)
        schema = parse_google_form.parse_form_payload(payload, source_url="https://example.com/form2")
        questions = schema["sections"][0]["questions"]

        self.assertEqual(questions[0]["type"], "checkbox")
        self.assertTrue(questions[0]["required"])
        self.assertEqual(questions[0]["options"], ["Reddit", "YouTube", "X"])
        self.assertEqual(questions[1]["type"], "dropdown")
        self.assertFalse(questions[1]["required"])
        self.assertEqual(questions[1]["options"], ["North", "South"])


class TestValidatePanel(unittest.TestCase):
    """Tests for persona panel validation, X vs X-1 variance, and wording audit."""

    def _sample_personas(self) -> list[dict]:
        return [
            {
                "id": "p001",
                "display_name": "Alex",
                "age": 27,
                "age_band": "26-35",
                "gender": "Female",
                "temperament": "agreeable",
                "domain_context": "Daily user",
                "behavioral_traits": "Values speed and simple UI",
                "answering_guidance": "Score usability high",
                "grounding_refs": ["https://reddit.com/r/test/1"],
            },
            {
                "id": "p002",
                "display_name": "Marcus",
                "age": 40,
                "age_band": "36-45",
                "gender": "Male",
                "temperament": "demanding",
                "domain_context": "Power user hit billing bug",
                "behavioral_traits": "Strict on pricing and support",
                "answering_guidance": "Score pricing low",
                "grounding_refs": ["https://reddit.com/r/test/2"],
            },
        ]

    def test_valid_panel_passes(self) -> None:
        errors, warnings = validate_panel.validate_panel(self._sample_personas(), expected_count=2)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_adjacent_identical_likert_warns_and_wording_audit_flags(self) -> None:
        schema = {
            "sections": [
                {
                    "section_id": "Q",
                    "title": "Main",
                    "questions": [
                        {"question_id": "Q1", "type": "scale", "required": True},
                    ],
                }
            ]
        }
        responses = [
            {"persona_id": "p001", "answers": {"Q1": 4}},
            {"persona_id": "p002", "answers": {"Q1": 4}},
        ]
        errors, warnings = validate_panel.validate_responses(self._sample_personas(), responses, schema)
        self.assertEqual(errors, [])
        self.assertTrue(any("X vs X-1" in w for w in warnings))
        self.assertTrue(any("Wording audit" in w for w in warnings))

    def test_panel_errors_and_jsonl_loading(self) -> None:
        personas = self._sample_personas()
        broken = [
            personas[0],
            {
                "id": "p001",
                "display_name": "Clone",
                "age": 30,
                "age_band": "26-35",
                "gender": "Male",
                "temperament": "demanding",
                "domain_context": "Test",
                "behavioral_traits": "Values speed and simple UI",
                "answering_guidance": "Strict",
                "grounding_refs": [],
            },
            {"id": "p003"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            jsonl_path = Path(tmp) / "panel.jsonl"
            jsonl_path.write_text("\n".join(json.dumps(p) for p in broken) + "\n", encoding="utf-8")
            loaded = validate_panel.load_records(jsonl_path, "personas")

        errors, warnings = validate_panel.validate_panel(loaded, expected_count=2)
        self.assertTrue(any("Expected 2 personas, found 3." in e for e in errors))
        self.assertTrue(any("Duplicate persona id: p001" in e for e in errors))
        self.assertTrue(any("duplicates behavioral_traits" in e for e in errors))
        self.assertTrue(any("missing fields" in e for e in errors))
        self.assertTrue(any("no grounding_refs" in w for w in warnings))

    def test_missing_required_response_and_neutrality_warning(self) -> None:
        schema = {
            "sections": [
                {
                    "section_id": "Q",
                    "title": "Main",
                    "questions": [
                        {"question_id": "Q1", "type": "scale", "required": True},
                        {"question_id": "Q2", "type": "radio", "required": True},
                    ],
                }
            ]
        }
        responses = [
            {"persona_id": "p001", "answers": {"Q1": 3, "Q2": ""}},
            {"persona_id": "p002", "answers": {"Q1": 4, "Q2": "Yes"}},
        ]
        errors, warnings = validate_panel.validate_responses(self._sample_personas(), responses, schema)
        self.assertTrue(any("missing required answer for Q2" in e for e in errors))
        self.assertTrue(any("neutral-midpoint ratio" in w for w in warnings))


class TestExportResults(unittest.TestCase):
    """Tests for CSV, JSON, soft distribution, and optional Excel/persona doc export."""

    def test_persona_md_txt_and_optional_docx_pdf(self) -> None:
        personas = [
            {
                "id": "p001",
                "display_name": "Alex Rivera",
                "email": "alex1998@gmail.com",
                "age": 28,
                "age_band": "26-35",
                "gender": "Female",
                "region": "Austin",
                "education": "Bachelor",
                "occupation": "Analyst",
                "income_bracket": "$70k",
                "segment_label": "Regular",
                "temperament": "agreeable",
                "domain_context": "Daily SaaS user",
                "behavioral_traits": "Compares alternatives",
                "answering_guidance": "Rate UX 4-5",
                "grounding_refs": ["https://reddit.com/r/example/1"],
                "evidence_snippets": [{"platform": "reddit", "url": "https://reddit.com/r/example/1", "quote": "Good UX"}],
                "submission_status": "submitted",
            }
        ]
        md = export_results.render_personas_markdown(personas, survey_title="SaaS Survey")
        self.assertIn("# Persona Profiles: SaaS Survey", md)
        self.assertIn("Alex Rivera", md)
        self.assertIn("https://reddit.com/r/example/1", md)
        self.assertIn("Good UX", md)

        txt = export_results.render_personas_text(personas, survey_title="SaaS Survey")
        self.assertIn("PERSONA PROFILES: SaaS Survey", txt)
        self.assertIn("Behavioral Traits: Compares alternatives", txt)

        with tempfile.TemporaryDirectory() as tmp:
            docx_res = export_results.write_persona_docx(Path(tmp) / "p.docx", personas, "SaaS Survey")
            pdf_res = export_results.write_persona_pdf(Path(tmp) / "p.pdf", personas, "SaaS Survey")
            self.assertIsInstance(docx_res, bool)
            self.assertIsInstance(pdf_res, bool)

    def test_ab_comparison_report_and_xlsx(self) -> None:
        schema = {
            "title": "Pricing A/B",
            "sections": [
                {
                    "section_id": "Q",
                    "title": "Value",
                    "questions": [
                        {"question_id": "Q1", "type": "scale", "scale_min": 1, "scale_max": 5, "text": "Fair price"},
                    ],
                }
            ],
        }
        sum_a = export_results.build_summary(schema, [{"persona_id": "p001", "answers": {"Q1": 2}}, {"persona_id": "p002", "answers": {"Q1": 3}}])
        sum_b = export_results.build_summary(schema, [{"persona_id": "p001", "answers": {"Q1": 4}}, {"persona_id": "p002", "answers": {"Q1": 5}}])
        comp = export_results.build_ab_comparison(sum_a, sum_b, label_a="Plan A", label_b="Plan B")
        self.assertEqual(comp[0]["mean_a"], 2.5)
        self.assertEqual(comp[0]["mean_b"], 4.5)
        self.assertEqual(comp[0]["mean_delta"], 2.0)
        self.assertIn("Plan B higher", comp[0]["direction"])

        md = export_results.render_ab_comparison_markdown(comp, survey_title="Pricing A/B", label_a="Plan A", label_b="Plan B")
        self.assertIn("# A/B Comparison Report: Pricing A/B", md)
        self.assertIn("+2.000", md)

    def test_merge_submission_log_and_behavioral_axes(self) -> None:
        personas = [
            {
                "id": "p001",
                "display_name": "Alex",
                "temperament": "agreeable",
                "decision_driver": "price_first",
                "response_style": "terse_casual",
                "prior_experience": "occasional_user",
                "submission_status": "pending",
            }
        ]
        responses = [{"persona_id": "p001", "answers": {"Q1": 4}}]
        ledger = {
            "submissions": [
                {"persona_id": "p001", "attempt": 1, "status": "failed_before_submit", "started_at": "2026-12-11T10:00:00Z"},
                {"persona_id": "p001", "attempt": 2, "status": "submitted", "confirmed_at": "2026-12-11T10:05:00Z"},
            ]
        }
        m_personas, m_responses = export_results.merge_submission_log(personas, responses, ledger)
        # Inputs stay immutable.
        self.assertEqual(personas[0]["submission_status"], "pending")
        self.assertEqual(m_personas[0]["submission_status"], "submitted")
        self.assertEqual(m_personas[0]["submitted_at"], "2026-12-11T10:05:00Z")
        self.assertEqual(m_responses[0]["submission_status"], "submitted")

        md = export_results.render_personas_markdown(m_personas, survey_title="Test")
        txt = export_results.render_personas_text(m_personas, survey_title="Test")
        self.assertIn("Driver: price_first | Style: terse_casual | Experience: occasional_user", md)
        self.assertIn("Driver: price_first | Style: terse_casual | Experience: occasional_user", txt)

    def test_export_csv_json_and_optional_xlsx(self) -> None:
        schema = {
            "survey_id": "test-001",
            "sections": [
                {
                    "section_id": "Q",
                    "title": "Experience",
                    "questions": [
                        {"question_id": "Q1", "type": "scale", "scale_min": 1, "scale_max": 5, "text": "Fair price"},
                        {"question_id": "Q2", "type": "paragraph", "text": "Feedback"},
                    ],
                }
            ],
        }
        personas = [
            {
                "id": "p001",
                "display_name": "Alex",
                "email": "alex1998@gmail.com",
                "age": 28,
                "age_band": "26-35",
                "gender": "Female",
                "region": "Austin",
                "temperament": "agreeable",
                "segment_label": "Regular",
                "grounding_refs": ["https://reddit.com/r/example/1"],
                "evidence_snippets": [{"platform": "reddit", "url": "https://reddit.com/r/example/1", "quote": "Fair pricing"}],
                "submission_status": "submitted",
            }
        ]
        responses = [{"persona_id": "p001", "answers": {"Q1": 4, "Q2": "Works well overall."}}]
        evidence = {"segments": [{"label": "Regular", "share_pct": 100, "typical_temperament": "agreeable", "core_stance": "Likes UX"}], "sources": []}

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            summary = export_results.build_summary(schema, responses)
            self.assertIn("4", summary[0]["soft_distribution"])
            csv_path = out_dir / "responses.csv"
            export_results.write_csv(csv_path, schema, personas, responses)
            self.assertTrue(csv_path.exists())
            csv_text = csv_path.read_text(encoding="utf-8-sig")
            self.assertIn("alex1998@gmail.com", csv_text)
            self.assertIn("https://reddit.com/r/example/1", csv_text)
            self.assertIn("submitted", csv_text)

            xlsx_ok = export_results.write_xlsx(
                out_dir / "survey-output.xlsx",
                schema,
                personas,
                responses,
                summary,
                evidence,
            )
            if xlsx_ok:
                self.assertTrue((out_dir / "survey-output.xlsx").exists())

    def test_checkbox_and_dropdown_summary_and_csv_joining(self) -> None:
        schema = {
            "survey_id": "test-002",
            "sections": [
                {
                    "section_id": "Q",
                    "title": "Channels",
                    "questions": [
                        {"question_id": "Q1", "type": "checkbox", "text": "Apps used"},
                        {"question_id": "Q2", "type": "dropdown", "text": "City"},
                    ],
                }
            ],
        }
        personas = [
            {"id": "p001", "display_name": "Alex", "age_band": "26-35", "gender": "Female", "region": "Austin", "temperament": "agreeable", "segment_label": "A"},
            {"id": "p002", "display_name": "Sam", "age_band": "36-45", "gender": "Male", "region": "Boston", "temperament": "demanding", "segment_label": "B"},
        ]
        responses = [
            {"persona_id": "p001", "answers": {"Q1": ["Reddit", "YouTube"], "Q2": "Austin"}},
            {"persona_id": "p002", "answers": {"Q1": ["Reddit"], "Q2": "Boston"}},
        ]
        summary = export_results.build_summary(schema, responses)
        self.assertEqual(summary[0]["discrete_counts"], {"Reddit": 2, "YouTube": 1})
        self.assertEqual(summary[1]["discrete_counts"], {"Austin": 1, "Boston": 1})

        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "responses.csv"
            export_results.write_csv(csv_path, schema, personas, responses)
            csv_text = csv_path.read_text(encoding="utf-8-sig")
            self.assertIn("Reddit; YouTube", csv_text)
            self.assertIn("Boston", csv_text)


class TestFetchSocialPulse(unittest.TestCase):
    """Offline parser and Markdown rendering tests for fetch_social_pulse.py."""

    def test_parse_reddit_search_and_comments(self) -> None:
        raw_search = json.dumps({
            "data": {
                "children": [
                    {
                        "data": {
                            "title": "Honest review after 6 months",
                            "permalink": "/r/test/comments/abc/honest_review/",
                            "author": "user1",
                            "score": 42,
                            "num_comments": 10,
                            "selftext": "Good product but pricey.",
                        }
                    }
                ]
            }
        })
        posts = fetch_social_pulse.parse_reddit_search_json(raw_search, limit=3)
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0]["url"], "https://www.reddit.com/r/test/comments/abc/honest_review/")

        raw_comments = json.dumps([
            {},
            {
                "data": {
                    "children": [
                        {"kind": "t1", "data": {"body": "[deleted]"}},
                        {"kind": "t1", "data": {"body": "Support was slow for me."}},
                    ]
                }
            },
        ])
        comments = fetch_social_pulse.parse_reddit_comments_json(raw_comments, max_comments=3)
        self.assertEqual(comments, ["Support was slow for me."])

    def test_parse_google_news_rss_and_youtube_parsers(self) -> None:
        rss_xml = (
            "<rss><channel><item>"
            "<title>Survey Topic Review</title>"
            "<link>https://example.com/news</link>"
            "<pubDate>Mon, 01 Dec 2026 00:00:00 GMT</pubDate>"
            "<description>&lt;p&gt;Consumers complain about fees.&lt;/p&gt;</description>"
            "</item></channel></rss>"
        )
        news = fetch_social_pulse.parse_google_news_rss(rss_xml, limit=2)
        self.assertEqual(len(news), 1)
        self.assertEqual(news[0]["text"], "Consumers complain about fees.")

        yt_html = '<script>var ytInitialData = {"contents":{"videoRenderer":{"videoId":"vid123","title":{"runs":[{"text":"Coffee App Review"}]}}}};</script>'
        videos = fetch_social_pulse.parse_youtube_search_html(yt_html, limit=2)
        self.assertEqual(len(videos), 1)
        self.assertEqual(videos[0]["url"], "https://www.youtube.com/watch?v=vid123")

        cap_xml = "<transcript><text start='0'>Too expensive</text><text start='2'>but fast.</text></transcript>"
        self.assertEqual(fetch_social_pulse.parse_youtube_transcript_xml(cap_xml), "Too expensive but fast.")

    def test_render_research_markdown(self) -> None:
        md = fetch_social_pulse.render_research_markdown({
            "query": "coffee app",
            "locale": {"lang": "en", "country": "US"},
            "source_status": {"reddit": "ok"},
            "items": [{"title": "Thread 1", "url": "https://reddit.com/1", "platform": "reddit", "text": "Great UI", "comments": ["Nice!"]}],
        })
        self.assertIn("## Recommended Follow-up Interview Questions", md)
        self.assertIn("Thread 1", md)

    def test_parse_hn_and_html_title_extraction(self) -> None:
        raw_hn = json.dumps({
            "hits": [
                {
                    "objectID": "999",
                    "title": "Ask HN: Survey fatigue?",
                    "url": "",
                    "points": 55,
                    "num_comments": 12,
                    "story_text": "<p>Users dislike long forms.</p>",
                }
            ]
        })
        stories = fetch_social_pulse.parse_hn_search_json(raw_hn, limit=2)
        self.assertEqual(len(stories), 1)
        self.assertEqual(stories[0]["url"], "https://news.ycombinator.com/item?id=999")
        self.assertEqual(stories[0]["text"], "Users dislike long forms.")

        html = "<html><head><title>Review Blog &amp; Forum</title></head><body><script>x=1</script><p>Great app.</p></body></html>"
        self.assertEqual(fetch_social_pulse.extract_title_from_html(html), "Review Blog & Forum")
        self.assertEqual(fetch_social_pulse.strip_html_text(html), "Review Blog & Forum Great app.")

    def test_extract_tables_from_html(self) -> None:
        html = (
            "<table><tr><th>Region</th><th>Share</th></tr>"
            "<tr><td>North</td><td>45%</td></tr>"
            "<tr><td>South</td><td>55%</td></tr></table>"
        )
        tables = fetch_social_pulse.extract_tables_from_html(html)
        self.assertEqual(len(tables), 1)
        self.assertEqual(tables[0]["headers"], ["Region", "Share"])
        self.assertEqual(tables[0]["row_count"], 2)
        self.assertEqual(tables[0]["rows"][0], {"Region": "North", "Share": "45%"})

    def test_deduplicate_sentiment_and_table_markdown_preview(self) -> None:
        items = [
            {"title": "App A", "url": "https://reddit.com/r/a/1/", "platform": "reddit", "text": "Great and reliable", "comments": ["Love it"]},
            {"title": "App A dup", "url": "https://reddit.com/r/a/1", "platform": "reddit", "text": "Great", "comments": ["Smooth"]},
            {
                "title": "App B",
                "url": "https://example.com/b",
                "platform": "web_page",
                "text": "Overpriced and broken",
                "comments": [],
                "tables": [{"table_index": 1, "headers": ["Tier", "Price"], "row_count": 1, "rows": [{"Tier": "Pro", "Price": "$20"}]}],
            },
        ]
        deduped = fetch_social_pulse.deduplicate_items(items)
        self.assertEqual(len(deduped), 2)
        self.assertEqual(deduped[0]["comments"], ["Love it", "Smooth"])

        breakdown = fetch_social_pulse.compute_sentiment_breakdown(deduped)
        self.assertEqual(breakdown["counts"]["positive"], 1)
        self.assertEqual(breakdown["counts"]["negative"], 1)

        md = fetch_social_pulse.render_research_markdown({
            "fetched_at": "2026-12-11T00:00:00+00:00",
            "query": "app gia re",
            "locale": {"lang": "vi", "country": "VN"},
            "source_status": {"reddit": "ok"},
            "sentiment_breakdown": breakdown,
            "items": deduped,
        })
        self.assertIn("2026-12-11T00:00:00+00:00", md)
        self.assertIn("| Tier | Price |", md)
        self.assertIn("app gia re", md)

    def test_redact_pii_masks_emails_and_phones_without_breaking_dates(self) -> None:
        raw = "Contact user@example.org or +84 912 345 678 on 2026-12-11."
        cleaned = fetch_social_pulse.redact_pii(raw)
        self.assertIn("[redacted-email]", cleaned)
        self.assertIn("[redacted-phone]", cleaned)
        self.assertIn("2026-12-11", cleaned)
        self.assertNotIn("user@example.org", cleaned)
        self.assertNotIn("912 345 678", cleaned)

        scrubbed = fetch_social_pulse.sanitize_items([
            {
                "title": "Reach me at bob@domain.com",
                "text": "Call 0987654321",
                "comments": ["Mail alice@test.vn"],
                "tables": [{"table_index": 1, "headers": ["Contact"], "row_count": 1, "rows": [{"Contact": "hr@corp.io"}]}],
            }
        ])
        self.assertEqual(scrubbed[0]["title"], "Reach me at [redacted-email]")
        self.assertEqual(scrubbed[0]["text"], "Call [redacted-phone]")
        self.assertEqual(scrubbed[0]["comments"][0], "Mail [redacted-email]")
        self.assertEqual(scrubbed[0]["tables"][0]["rows"][0]["Contact"], "[redacted-email]")

    def test_main_html_extraction_and_negation_sentiment(self) -> None:
        raw_html = (
            "<html><body><nav>Home Pricing Login Sign Up Menu Links</nav>"
            "<article><p>Real user review: the checkout experience is smooth and transparent "
            "compared to older tools we tried last year.</p></article>"
            "<footer>Copyright 2026</footer></body></html>"
        )
        extracted = fetch_social_pulse.extract_main_html_text(raw_html, max_chars=400)
        self.assertIn("Real user review", extracted)
        self.assertNotIn("Home Pricing Login", extracted)
        self.assertNotIn("Copyright 2026", extracted)

        self.assertEqual(
            fetch_social_pulse.classify_item_sentiment({"title": "Not worth it", "text": "Service is not reliable", "comments": []}),
            "negative",
        )
        self.assertEqual(
            fetch_social_pulse.classify_item_sentiment({"title": "Đánh giá", "text": "Không tốt chút nào", "comments": []}),
            "negative",
        )
        self.assertEqual(
            fetch_social_pulse.classify_item_sentiment({"title": "Giá", "text": "Không đắt và rất nhanh", "comments": []}),
            "positive",
        )

    def test_promo_stale_stub_filtering_section_coverage_and_corroboration(self) -> None:
        from datetime import datetime, timezone

        now = datetime(2026, 12, 12, tzinfo=timezone.utc)
        raw_items = [
            {"platform": "reddit", "title": "Use code SAVE20", "text": "Sponsored review with affiliate link", "published_at": "2026-11-01", "comments": []},
            {"platform": "reddit", "title": "Stub", "text": "short", "published_at": "2026-11-01", "comments": []},
            {"platform": "reddit", "title": "Old post", "text": "Pricing felt fair back in 2020 with lots of text here.", "published_at": "2020-01-10", "comments": []},
            {"platform": "reddit", "title": "Pricing review", "text": "Pricing surge during peak hours feels frustrating and slow.", "published_at": "2026-10-01", "score": 120, "comments": ["Agree on surge pricing"]},
            {"platform": "youtube", "title": "Honest video review", "text": "Surge pricing and slow checkout support frustrated commuters.", "published_at": "2026-11-15", "score": 50, "comments": []},
        ]
        kept, stats = fetch_social_pulse.filter_and_score_items(
            raw_items,
            min_text_len=20,
            max_age_days=365,
            exclude_promo=True,
            now=now,
        )
        self.assertEqual(stats, {"promo": 1, "short_stub": 1, "stale": 1})
        self.assertEqual(len(kept), 2)
        self.assertGreater(kept[0]["weight"], 1.0)

        schema = {
            "sections": [
                {"section_id": "S1", "title": "Pricing", "questions": [{"text": "How fair is surge pricing?"}]},
                {"section_id": "S2", "title": "Privacy", "questions": [{"text": "Do you trust data encryption?"}]},
            ]
        }
        cov = fetch_social_pulse.analyze_section_coverage(kept, schema)
        self.assertEqual(cov["missing_sections"], ["S2"])
        self.assertEqual(kept[0]["matched_sections"], ["S1"])

        corroborated = fetch_social_pulse.compute_corroborated_themes(kept, min_platforms=2)
        terms = [c["term"] for c in corroborated]
        self.assertIn("pricing", terms)
        self.assertIn("surge", terms)

        breakdown = fetch_social_pulse.compute_sentiment_breakdown(kept)
        self.assertIn("weighted_percentages", breakdown)
        md = fetch_social_pulse.render_research_markdown({
            "fetched_at": "2026-12-12T00:00:00+00:00",
            "query": "ride app",
            "locale": {"lang": "en", "country": "US"},
            "source_status": {"reddit": "ok", "youtube": "ok"},
            "sentiment_breakdown": breakdown,
            "corroborated_themes": corroborated,
            "section_coverage": cov,
            "items": kept,
        })
        self.assertIn("## Cross-Source Corroborated Themes", md)
        self.assertIn("## Survey Section Coverage", md)
        self.assertIn("Coverage Gap Warning", md)


class TestPlanPanelQuotas(unittest.TestCase):
    """Tests for deterministic temperament and segment quota planning."""

    def test_recommended_post_budget_and_quota_allocation(self) -> None:
        plan_panel_quotas = load_module("plan_panel_quotas", "plan_panel_quotas.py")
        self.assertEqual(plan_panel_quotas.recommended_post_budget(4), 12)
        self.assertEqual(plan_panel_quotas.recommended_post_budget(15), 30)
        self.assertEqual(plan_panel_quotas.recommended_post_budget(50), 40)

        evidence = {
            "sentiment_breakdown": {"percentages": {"positive": 60.0, "neutral_mixed": 20.0, "negative": 20.0}},
            "segments": [
                {"label": "Students", "share_pct": 35, "typical_temperament": "demanding"},
                {"label": "Professionals", "share_pct": 65, "typical_temperament": "agreeable"},
            ],
            "items": [{"url": f"https://example.com/{i}"} for i in range(15)],
        }
        plan = plan_panel_quotas.plan_quotas(evidence, count=20)
        self.assertEqual(sum(plan["temperament_quotas"].values()), 20)
        self.assertEqual(plan["temperament_quotas"]["demanding"], 4)
        self.assertEqual(sum(s["count"] for s in plan["segment_quotas"]), 20)
        self.assertEqual(plan["evidence_audit"]["coverage_status"], "sufficient")

    def test_demanding_floor_enforced_when_negative_is_zero(self) -> None:
        plan_panel_quotas = load_module("plan_panel_quotas", "plan_panel_quotas.py")
        evidence = {"sentiment_breakdown": {"percentages": {"positive": 100.0, "neutral_mixed": 0.0, "negative": 0.0}}, "items": []}
        plan = plan_panel_quotas.plan_quotas(evidence, count=10)
        self.assertEqual(sum(plan["temperament_quotas"].values()), 10)
        self.assertGreaterEqual(plan["temperament_quotas"]["demanding"], 1)
        self.assertEqual(plan["evidence_audit"]["coverage_status"], "thin")


if __name__ == "__main__":
    unittest.main()
