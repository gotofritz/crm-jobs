"""The read-only board.

These tests go through the rendered page, because the board is markup plus one
stylesheet and the only way to check the boundary between data and looks is to look at what
the template emits: identity as `data-state` and `data-group`, never an
appearance.
"""

import datetime as dt
import re

import pytest
from django.test import Client
from django.utils import timezone
from pytest_django.fixtures import DjangoAssertNumQueries

from jobs.models import Company, Group, Note, Opportunity, State, Step

BOARD_URL = "/"

_DETAILS = re.compile(r"<details\b.*?</details>", re.DOTALL)
# The track holds `<article>` cards and no nested `<div>`, so this stops at its
# own closing tag.
_TRACK = re.compile(r"<div class=\"opportunity__track\"[^>]*>(.*?)</div>", re.DOTALL)
_ROW = re.compile(r"<section class=\"opportunity\"[^>]*>(.*?)</section>", re.DOTALL)
# The summary card holds no nested `<article>`, so this stops at its own tag.
_SUMMARY = re.compile(r"<article class=\"card card--summary\"[^>]*>(.*?)</article>", re.DOTALL)


def render_board() -> str:
    """The board's HTML."""
    return Client().get(BOARD_URL).content.decode()


def add_opportunity(company: Company, *, title: str, **fields: object) -> Opportunity:
    """A live opportunity at `company`."""
    return Opportunity.objects.create(
        company=company, title=title, date=dt.date(2026, 1, 5), **fields
    )


def add_step(opportunity: Opportunity, *, slug: str, date: str, title: str = "") -> Step:
    """A saved step in one of the seeded states."""
    return Step.objects.create(
        opportunity=opportunity,
        state=State.objects.get(slug=slug),
        date=dt.date.fromisoformat(date),
        title=title or slug,
    )


# @openspec board#opening-the-board
@pytest.mark.usefixtures("db")
def test_the_board_answers_at_the_root() -> None:
    """`GET /` is the whole app."""
    response = Client().get(BOARD_URL)

    assert response.status_code == 200


# @openspec board#no-steps
def test_an_opportunity_with_no_steps_still_renders(opportunity: Opportunity) -> None:
    """A brand new row has a summary card and nothing to its right."""
    html = render_board()

    assert f'id="opportunity-{opportunity.pk}"' in html
    assert opportunity.title in html
    assert "card--summary" in html
    assert "card--step" not in html


# @openspec steps#several-settled
def test_steps_render_newest_first(opportunity: Opportunity) -> None:
    """Newest to the left of the steps, oldest to the right."""
    add_step(opportunity, slug="going-well", date="2026-01-06", title="first call")
    add_step(opportunity, slug="going-well", date="2026-03-02", title="offer chat")
    add_step(opportunity, slug="going-well", date="2026-02-01", title="tech screen")

    html = render_board()

    assert [html.index(title) for title in ("offer chat", "tech screen", "first call")] == sorted(
        html.index(title) for title in ("offer chat", "tech screen", "first call")
    )


# @openspec board#attention-first
def test_the_board_orders_its_rows_by_the_rules(company: Company) -> None:
    """The board renders `in_board_order`; ordering.py decides it, not the template."""
    calm = add_opportunity(company, title="calm row")
    add_step(calm, slug="going-well", date="2026-06-01")
    alarmed = add_opportunity(company, title="alarmed row")
    add_step(alarmed, slug="error", date="2026-01-01")

    html = render_board()

    assert html.index("alarmed row") < html.index("calm row")


# @openspec states#name-printed
def test_step_cards_carry_their_state_and_group(opportunity: Opportunity) -> None:
    """The template emits identity; CSS turns it into colour."""
    add_step(opportunity, slug="bad-feeling", date="2026-02-01")

    html = render_board()

    assert 'data-state="bad-feeling"' in html
    assert 'data-group="complete"' in html


# @openspec states#new-state
def test_a_state_with_no_rule_of_its_own_renders_in_its_groups_colours(
    opportunity: Opportunity, palette_css: str
) -> None:
    """Adding a state is a data change: no CSS written, no broken card."""
    on_hold = State.objects.create(slug="on-hold", name="ON_HOLD", group=Group.DUE, sort_order=13)
    Step.objects.create(opportunity=opportunity, state=on_hold, date=dt.date(2026, 2, 1))

    html = render_board()

    assert 'data-state="on-hold"' in html
    assert 'data-group="due"' in html
    assert '[data-state="on-hold"]' not in palette_css
    assert '[data-group="due"]' in palette_css


# @openspec states#name-printed
def test_the_state_name_is_printed_on_every_card(opportunity: Opportunity) -> None:
    """Colour is never the only channel — the name is on the card too."""
    add_step(opportunity, slug="ghosted", date="2026-02-01")

    assert "Ghosted" in render_board()


def test_no_template_comment_reaches_the_page(opportunity: Opportunity) -> None:
    """Django's `{# #}` is single-line only, so a wrapped one renders as body text.

    Every partial has to be on the page for this to mean anything, so the row
    needs a step and a comment as well as a summary card.
    """
    opportunity.job_description = "a pasted job ad"
    opportunity.save()
    Note.objects.create(opportunity=opportunity, body="not sure about this")
    add_step(opportunity, slug="going-well", date="2026-02-01")

    html = render_board()

    assert "card--step" in html
    assert "{#" not in html
    assert "#}" not in html


def test_the_steps_sit_in_a_track_of_their_own(opportunity: Opportunity) -> None:
    """A row is two blocks, and the steps block holds a track and its arrows."""
    add_step(opportunity, slug="going-well", date="2026-02-01", title="panel")
    add_step(opportunity, slug="due", date="2026-03-01", title="references")

    html = render_board()
    track = _TRACK.search(html)

    assert track is not None
    assert track[1].count("card--step") == 2
    assert "card--summary" not in track[1]
    assert "steps__arrow" not in track[1]


# @openspec board#no-steps
@pytest.mark.usefixtures("opportunity")
def test_a_row_with_no_steps_still_has_a_track_to_put_them_in() -> None:
    """Phase 4 swaps steps into it, so it is there whether or not it holds any yet."""
    assert "opportunity__track" in render_board()


# @openspec states#nothing-to-say
def test_a_step_in_the_default_state_prints_no_state_name(opportunity: Opportunity) -> None:
    """UNREMARKABLE has an empty name, so its card shows the step and no label."""
    add_step(opportunity, slug="unremarkable", date="2026-02-01", title="Applied via site")

    html = render_board()

    assert "Applied via site" in html
    assert 'data-state="unremarkable"' in html
    # One subtitle on the page: the summary card's company. The step card has none.
    assert html.count('class="card__subtitle"') == 1


# @openspec job-descriptions#long-ad
def test_a_long_job_description_is_collapsed_behind_a_details(opportunity: Opportunity) -> None:
    """The ad is 1870 characters in the sample export, so it opens rather than sits open."""
    opportunity.job_description = "lorem ipsum " * 167
    opportunity.save()

    html = render_board()

    collapsed = [block for block in _DETAILS.findall(html) if opportunity.job_description in block]

    assert len(opportunity.job_description) > 2000
    assert collapsed, "a 2000 character job description has to sit behind a <details>"


# @openspec job-descriptions#no-ad
@pytest.mark.usefixtures("opportunity")
def test_a_row_with_no_job_description_has_nothing_to_expand() -> None:
    """An empty `<details>` is a control that does nothing."""
    assert "<details" not in render_board()


# @openspec board#archived-opportunity
def test_the_board_shows_live_rows_and_counts_the_archived(company: Company) -> None:
    """Not seeing archived rows is the point of archiving; the count is all that leaks."""
    add_opportunity(company, title="still going")
    add_opportunity(company, title="put away", archived_at=timezone.now())

    html = render_board()

    assert "still going" in html
    assert "put away" not in html
    assert "1 archived" in html


# @openspec board#three-rows
def test_the_board_costs_the_same_however_many_rows_it_has(
    company: Company, django_assert_num_queries: DjangoAssertNumQueries
) -> None:
    """Rows, steps, states, a step's contacts, notes, and the archived count.

    Six, and six whatever the board holds. The count is the point, not the
    number: each is one prefetch, so adding a thing the card prints costs one
    more query in total rather than one more per row.
    """
    for index in range(3):
        row = add_opportunity(company, title=f"row {index}")
        add_step(row, slug="due", date="2026-01-01")

    with django_assert_num_queries(6):
        render_board()


# @openspec job-descriptions#long-ad
def test_the_job_description_opens_a_row_below_the_steps(opportunity: Opportunity) -> None:
    """An 18rem summary cannot hold a pasted ad, and the steps must not be pushed down."""
    opportunity.job_description = "We are looking for an experienced engineer."
    opportunity.save()
    add_step(opportunity, slug="going-well", date="2026-02-01", title="panel")

    row = _ROW.search(render_board())

    assert row is not None
    assert "opportunity__description" in row[1]
    assert row[1].index("opportunity__description") > row[1].index("opportunity__steps")


# @openspec job-descriptions#not-in-the-summary
def test_the_job_description_is_not_in_the_summary_card(opportunity: Opportunity) -> None:
    """It is the row's own block, not a fact about the application."""
    opportunity.job_description = "We are looking for an experienced engineer."
    opportunity.save()

    summary = _SUMMARY.search(render_board())

    assert summary is not None
    assert opportunity.job_description not in summary[1]


# @openspec notes#three-notes
def test_notes_render_as_a_bullet_list_newest_first(opportunity: Opportunity) -> None:
    """A note is a row, so the card prints a list of them, in `ordered_notes` order."""
    for day, body in ((2, "applied on a whim"), (28, "still nothing"), (14, "recruiter called")):
        Note.objects.create(
            opportunity=opportunity,
            body=body,
            created_at=dt.datetime(2026, 2, day, 9, 0, tzinfo=dt.UTC),
        )

    html = render_board()
    newest_first = ("still nothing", "recruiter called", "applied on a whim")

    assert "<ul" in html
    assert [html.index(body) for body in newest_first] == sorted(
        html.index(body) for body in newest_first
    )


# @openspec notes#new-note
def test_notes_are_in_the_summary_card(opportunity: Opportunity) -> None:
    """They belong to the application, not to any one step, so they sit with its facts."""
    Note.objects.create(opportunity=opportunity, body="not sure about this")

    summary = _SUMMARY.search(render_board())

    assert summary is not None
    assert "not sure about this" in summary[1]


# @openspec notes#no-notes
@pytest.mark.usefixtures("opportunity")
def test_a_row_with_no_notes_renders_no_list() -> None:
    """An empty bullet list is a heading with nothing under it."""
    assert "notes__list" not in render_board()
