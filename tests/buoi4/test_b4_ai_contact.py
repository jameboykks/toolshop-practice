"""Buoi 4 - B4.6: the AI-written contact test after review (reference answer)."""
import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage


@pytest.mark.ui
def test_contact_without_subject_shows_subject_required(page):
    """Goal: the contact form requires a subject.
    Precondition: guest user (not logged in).
    Expected: the error 'Subject is required' under the subject field."""
    contact = ContactPage(page).open()
    contact.first_name.fill("QA")
    contact.last_name.fill("Bot")
    contact.email.fill("qa@example.com")
    contact.message.fill("Automated test message that is long enough to pass validation.")
    contact.submit()
    expect(contact.errors).to_contain_text(["Subject is required"])


@pytest.mark.ui
def test_contact_attachment_with_content_is_rejected(page, tmp_path):
    """Goal: Toolshop only accepts an EMPTY attachment (0 bytes).
    Precondition: a non-empty .txt file.
    Expected: the message 'File should be empty.' and nothing is sent."""
    note = tmp_path / "note.txt"
    note.write_text("not empty")
    contact = ContactPage(page).open().fill_form(
        "QA", "Bot", "qa@example.com", "webmaster",
        "Automated test message that is long enough to pass validation.")
    contact.attach(note).submit()
    expect(contact.errors).to_contain_text(["File should be empty."])
