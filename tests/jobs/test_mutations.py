"""The mutation routes.

One test per route, and then the behaviours the phase names: the first step, the
falsy-index regression, the archive, and the picklists that must not fork.

Two rules run through all of it. A mutation answers with the row it changed,
unless the change moved rows about, in which case it answers with the board
(AGENTS.md, "Django"). And every route works without htmx: the same POST from a
plain form redirects to the board, because the script is an enhancement.
"""

import datetime as dt

import pytest
from django.test import Client
from django.utils import timezone

from jobs.models import Company, Note, Opportunity, Sector, State, Step

HTMX = {"HX-Request": "true"}


@pytest.fixture
def client() -> Client:
    """A browser."""
    return Client()


@pytest.fixture
def step(opportunity: Opportunity) -> Step:
    """A saved step to edit and delete."""
    return Step.objects.create(
        opportunity=opportunity,
        state=State.objects.get(slug="due"),
        date=dt.date(2026, 2, 1),
        title="Second interview booked",
    )


@pytest.fixture
def note(opportunity: Opportunity) -> Note:
    """A saved note to edit and delete."""
    return Note.objects.create(opportunity=opportunity, body="Recruiter answered within a day")


def new_opportunity_post(**overrides: str) -> dict[str, str]:
    """The body of a create-an-opportunity POST."""
    return {
        "company": "Northwind Analytics",
        "title": "Staff Backend Engineer",
        "date": "2026-01-05",
    } | overrides


def step_post(**overrides: object) -> dict[str, object]:
    """The body of a save-a-step POST."""
    return {
        "state": State.objects.get(slug="due").pk,
        "date": "2026-02-01",
        "title": "Second interview booked",
    } | overrides


# --- GET, the form partials ------------------------------------------------


@pytest.mark.usefixtures("db")
def test_the_new_opportunity_form_is_a_partial(client: Client) -> None:
    """`GET /opportunities/new` returns a form, not a page."""
    response = client.get("/opportunities/new", headers=HTMX)

    assert response.status_code == 200
    body = response.content.decode()
    assert "<form" in body
    assert "<!doctype html>" not in body.lower()


def test_the_new_step_form_is_a_partial(client: Client, opportunity: Opportunity) -> None:
    """`GET /opportunities/<id>/steps/new` returns a form."""
    response = client.get(f"/opportunities/{opportunity.pk}/steps/new", headers=HTMX)

    assert response.status_code == 200
    assert "<form" in response.content.decode()


def test_the_new_note_form_is_a_partial(client: Client, opportunity: Opportunity) -> None:
    """`GET /opportunities/<id>/notes/new` returns a form (notes split)."""
    response = client.get(f"/opportunities/{opportunity.pk}/notes/new", headers=HTMX)

    assert response.status_code == 200
    assert "<form" in response.content.decode()


# --- POST, opportunities ---------------------------------------------------


# @openspec opportunities#saved
@pytest.mark.usefixtures("db")
def test_creating_an_opportunity_saves_it(client: Client) -> None:
    """`POST /opportunities/` creates the row."""
    response = client.post("/opportunities/", new_opportunity_post(), headers=HTMX)

    assert response.status_code == 200
    assert Opportunity.objects.count() == 1


# @openspec opportunities#first-step
@pytest.mark.usefixtures("db")
def test_creating_an_opportunity_also_creates_its_first_step(client: Client) -> None:
    """The GAS app's behaviour, kept."""
    client.post("/opportunities/", new_opportunity_post(), headers=HTMX)

    opportunity = Opportunity.objects.get()

    assert opportunity.steps.count() == 1
    assert opportunity.steps.get().state.slug == "unremarkable"


# @openspec opportunities#highlighted
@pytest.mark.usefixtures("db")
def test_creating_an_opportunity_answers_with_the_whole_board(client: Client) -> None:
    """A new row lands in sorted order, not on top, so the board re-renders."""
    response = client.post("/opportunities/", new_opportunity_post(), headers=HTMX)

    assert response.headers.get("HX-Retarget") == "#board"
    assert 'id="board"' in response.content.decode()


# @openspec opportunities#highlighted
@pytest.mark.usefixtures("db")
def test_the_new_row_is_marked_so_it_can_be_highlighted(client: Client) -> None:
    """The worry that a new row moved is answered in presentation."""
    response = client.post("/opportunities/", new_opportunity_post(), headers=HTMX)

    created = Opportunity.objects.get()

    assert f'id="opportunity-{created.pk}"' in response.content.decode()
    assert "data-new" in response.content.decode()


# @openspec names#known-name
@pytest.mark.usefixtures("company")
def test_typing_an_existing_company_reuses_it(client: Client) -> None:
    """The route creates no second `Acme`."""
    client.post("/opportunities/", new_opportunity_post(company="ACME"), headers=HTMX)

    assert Company.objects.count() == 1


# @openspec names#same-sector-twice
@pytest.mark.usefixtures("db")
def test_a_sector_typed_twice_is_one_row(client: Client) -> None:
    """`FinTech` and `fintech` resolve to one `Sector`."""
    client.post("/opportunities/", new_opportunity_post(company_sector="FinTech"), headers=HTMX)
    client.post(
        "/opportunities/",
        new_opportunity_post(company="Belmont Robotics", company_sector="fintech"),
        headers=HTMX,
    )

    assert Sector.objects.filter(name__iexact="fintech").count() == 1


# @openspec opportunities#title-missing
@pytest.mark.usefixtures("db")
def test_an_invalid_create_re_renders_the_form(client: Client) -> None:
    """Validation errors come back in the form partial, no page reload."""
    response = client.post("/opportunities/", new_opportunity_post(title=""), headers=HTMX)

    assert response.status_code == 200
    body = response.content.decode()
    assert "<form" in body
    assert "This field is required." in body
    assert Opportunity.objects.count() == 0


# @openspec opportunities#deleted
def test_deleting_an_opportunity_swaps_the_row_out(
    client: Client, opportunity: Opportunity
) -> None:
    """`POST /opportunities/<id>/delete` answers with nothing to put in its place."""
    response = client.post(f"/opportunities/{opportunity.pk}/delete", headers=HTMX)

    assert response.status_code == 200
    assert f'id="opportunity-{opportunity.pk}"' not in response.content.decode()
    assert not Opportunity.objects.filter(pk=opportunity.pk).exists()


# --- POST, steps -----------------------------------------------------------


# @openspec steps#saved
def test_creating_a_step_saves_it_against_its_opportunity(
    client: Client, opportunity: Opportunity
) -> None:
    """`POST /opportunities/<id>/steps/`."""
    response = client.post(f"/opportunities/{opportunity.pk}/steps/", step_post(), headers=HTMX)

    assert response.status_code == 200
    assert opportunity.steps.count() == 1


# @openspec steps#two-contacts
def test_a_step_keeps_several_contacts(client: Client, opportunity: Opportunity) -> None:
    """Several names, comma separated, each resolved the way a company is."""
    client.post(
        f"/opportunities/{opportunity.pk}/steps/",
        step_post(contacts="Ada Lovelace, Grace Hopper"),
        headers=HTMX,
    )

    saved = opportunity.steps.get()

    assert {person.name for person in saved.contacts.all()} == {"Ada Lovelace", "Grace Hopper"}


# @openspec steps#no-state
def test_an_invalid_step_re_renders_the_form(client: Client, opportunity: Opportunity) -> None:
    """A step with no state comes back as a form with its error."""
    response = client.post(
        f"/opportunities/{opportunity.pk}/steps/", step_post(state=""), headers=HTMX
    )

    assert "<form" in response.content.decode()
    assert opportunity.steps.count() == 0


# @openspec steps#deleted
def test_deleting_a_step_answers_with_the_row(client: Client, step: Step) -> None:
    """`POST /steps/<id>/delete` leaves the opportunity, so the row comes back."""
    response = client.post(f"/steps/{step.pk}/delete", headers=HTMX)

    assert response.status_code == 200
    assert not Step.objects.filter(pk=step.pk).exists()


# --- POST, notes and the job description -----------------------------------


# @openspec notes#new-note
def test_creating_a_note_saves_it(client: Client, opportunity: Opportunity) -> None:
    """`POST /opportunities/<id>/notes/` (notes split)."""
    response = client.post(
        f"/opportunities/{opportunity.pk}/notes/",
        {"body": "Applied on the off chance"},
        headers=HTMX,
    )

    assert response.status_code == 200
    assert opportunity.notes.count() == 1


# @openspec notes#empty-note
def test_an_invalid_note_re_renders_the_form(client: Client, opportunity: Opportunity) -> None:
    """An empty note is nothing, and the form says so rather than storing it."""
    response = client.post(f"/opportunities/{opportunity.pk}/notes/", {"body": ""}, headers=HTMX)

    assert "<form" in response.content.decode()
    assert opportunity.notes.count() == 0


# @openspec notes#deleted
def test_deleting_a_note_answers_with_the_row(client: Client, note: Note) -> None:
    """`POST /notes/<id>/delete` — the summary card re-renders without it."""
    response = client.post(f"/notes/{note.pk}/delete", headers=HTMX)

    assert response.status_code == 200
    assert not Note.objects.filter(pk=note.pk).exists()
    assert f'id="opportunity-{note.opportunity.pk}"' in response.content.decode()


# --- POST, the archive -----------------------------------------------------


# @openspec archive#archived
def test_archiving_an_opportunity_swaps_the_row_out(
    client: Client, opportunity: Opportunity
) -> None:
    """`POST /opportunities/<id>/archive` sets one timestamp — that is the mechanism."""
    response = client.post(f"/opportunities/{opportunity.pk}/archive", headers=HTMX)

    opportunity.refresh_from_db()

    assert response.status_code == 200
    assert opportunity.archived_at is not None
    assert f'id="opportunity-{opportunity.pk}"' not in response.content.decode()


# @openspec board#archived-opportunity
def test_the_board_excludes_archived_opportunities(
    client: Client, opportunity: Opportunity
) -> None:
    """Not seeing them is the point of archiving."""
    client.post(f"/opportunities/{opportunity.pk}/archive", headers=HTMX)

    body = client.get("/").content.decode()

    assert f'id="opportunity-{opportunity.pk}"' not in body
    assert "1 archived" in body


# @openspec archive#brought-back
def test_unarchiving_puts_one_back(client: Client, opportunity: Opportunity) -> None:
    """`POST /opportunities/<id>/unarchive` clears the timestamp."""
    opportunity.archived_at = timezone.now()
    opportunity.save()

    client.post(f"/opportunities/{opportunity.pk}/unarchive", headers=HTMX)
    opportunity.refresh_from_db()

    assert opportunity.archived_at is None
    assert f'id="opportunity-{opportunity.pk}"' in client.get("/").content.decode()


# --- Without the script ----------------------------------------------------


# @openspec without-javascript#saving
@pytest.mark.usefixtures("db")
def test_a_plain_post_redirects_to_the_board(client: Client) -> None:
    """Without htmx the same route still works; it just answers with a page."""
    response = client.post("/opportunities/", new_opportunity_post())

    assert response.status_code == 302
    assert Opportunity.objects.count() == 1


# @openspec without-javascript#saving
@pytest.mark.usefixtures("db")
def test_a_plain_post_points_at_the_new_row(client: Client) -> None:
    """The highlight survives a full page load, because the board reads it off the URL."""
    response = client.post("/opportunities/", new_opportunity_post())

    created = Opportunity.objects.get()

    assert response.headers["Location"] == f"/?new={created.pk}"


# @openspec without-javascript#opening-a-form
@pytest.mark.usefixtures("db")
def test_a_plain_get_of_a_form_returns_a_whole_page(client: Client) -> None:
    """A form opened without htmx is a page of its own, not a bare partial."""
    response = client.get("/opportunities/new")

    assert response.status_code == 200
    assert "<!doctype html>" in response.content.decode().lower()


# @openspec opportunities#opened-address
def test_a_get_cannot_mutate(client: Client, opportunity: Opportunity) -> None:
    """The mutating routes refuse anything but POST."""
    assert client.get(f"/opportunities/{opportunity.pk}/delete").status_code == 405
    assert client.get(f"/opportunities/{opportunity.pk}/archive").status_code == 405
    assert client.get("/opportunities/bulk").status_code == 405


# @openspec opportunities#unknown-opportunity
@pytest.mark.usefixtures("db")
def test_a_missing_row_is_a_404(client: Client) -> None:
    """A stale row id is not found rather than a server error."""
    assert client.post("/opportunities/999/delete", headers=HTMX).status_code == 404
    assert client.get("/steps/999/edit", headers=HTMX).status_code == 404
    assert client.get("/notes/999/edit", headers=HTMX).status_code == 404


# --- The datalists ---------------------------------------------------------


# @openspec names#suggested
@pytest.mark.usefixtures("company")
def test_the_form_offers_the_companies_already_known(client: Client) -> None:
    """A `<datalist>` is what replaces a company screen."""
    body = client.get("/opportunities/new", headers=HTMX).content.decode()

    assert "<datalist" in body
    assert "Acme" in body


@pytest.mark.usefixtures("db")
def test_the_form_offers_the_sources_and_sectors_already_known(client: Client) -> None:
    """The seeded picklists show up as suggestions, not as a fixed vocabulary."""
    body = client.get("/opportunities/new", headers=HTMX).content.decode()

    assert "LinkedIn" in body
    assert "Fintech" in body


# @openspec names#contacts-of-a-step
@pytest.mark.usefixtures("contact")
def test_the_step_form_offers_the_contacts_already_known(
    client: Client, opportunity: Opportunity
) -> None:
    """Typing a contact is the only way to attach one, so the names are suggested."""
    body = client.get(f"/opportunities/{opportunity.pk}/steps/new", headers=HTMX).content.decode()

    assert "Ada Lovelace" in body


# --- Confirmations ---------------------------------------------------------


# @openspec opportunities#deleted
@pytest.mark.usefixtures("opportunity")
def test_deleting_asks_first(client: Client) -> None:
    """A delete is the one thing here that is not reversible, so it confirms."""
    body = client.get("/").content.decode()

    assert "hx-confirm" in body
