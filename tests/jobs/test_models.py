"""Model defaults, constraints and deletion rules."""

import datetime as dt

import pytest
from django.db.models import ProtectedError
from django.db.utils import IntegrityError
from django.utils import timezone

from jobs.models import (
    Company,
    Contact,
    Group,
    Note,
    Opportunity,
    Sector,
    Source,
    State,
    Step,
)


@pytest.mark.usefixtures("db")
def test_company_needs_only_a_name() -> None:
    """Every Company field but the name is optional."""
    company = Company.objects.create(name="Initech")
    assert company.url == ""
    assert company.linkedin_url == ""
    assert company.head_office == ""
    assert company.sector is None


def test_company_name_is_unique(company: Company) -> None:
    """Typing an existing company must reuse it, so the name is the key."""
    with pytest.raises(IntegrityError):
        Company.objects.create(name=company.name)


def test_contact_name_is_not_unique(contact: Contact) -> None:
    """Two people can share a name and the app cannot tell them apart."""
    namesake = Contact.objects.create(name=contact.name)
    assert namesake.pk != contact.pk


@pytest.mark.usefixtures("db")
def test_sector_name_is_unique() -> None:
    """Sector is a picklist, so one row per spelling."""
    Sector.objects.create(name="Robotics")
    with pytest.raises(IntegrityError):
        Sector.objects.create(name="Robotics")


@pytest.mark.usefixtures("db")
def test_source_name_is_unique() -> None:
    """Source is a picklist, so one row per spelling."""
    Source.objects.create(name="Careers page")
    with pytest.raises(IntegrityError):
        Source.objects.create(name="Careers page")


def test_state_slug_is_unique(state: State) -> None:
    """The slug is the CSS hook, so it has to identify the state."""
    with pytest.raises(IntegrityError):
        State.objects.create(slug=state.slug, name="OTHER", group=Group.DUE, sort_order=99)


@pytest.mark.usefixtures("db")
def test_state_has_no_colour_field() -> None:
    """The model layer never names a colour."""
    field_names = {field.name for field in State._meta.get_fields()}
    forbidden = {"colour", "color", "bg", "background", "fg", "foreground", "hex", "palette"}
    assert not field_names & forbidden


def test_opportunity_defaults(opportunity: Opportunity) -> None:
    """A new opportunity is live, unattributed, and carries neither an ad nor a note."""
    assert opportunity.job_description == ""
    assert list(opportunity.notes.all()) == []
    assert opportunity.archived_at is None
    assert opportunity.source is None
    assert opportunity.contact is None
    assert opportunity.created_at is not None
    assert opportunity.updated_at is not None


# @openspec names#company-in-use
def test_deleting_a_company_is_protected(opportunity: Opportunity) -> None:
    """Deleting a company must not silently take its opportunities."""
    with pytest.raises(ProtectedError):
        opportunity.company.delete()


# @openspec names#source-in-use
def test_deleting_a_source_keeps_the_opportunity(opportunity: Opportunity) -> None:
    """Losing who referred you does not invalidate the application."""
    source = Source.objects.create(name="Careers page")
    opportunity.source = source
    opportunity.save()

    source.delete()
    opportunity.refresh_from_db()

    assert opportunity.source is None


# @openspec names#contact-in-use
def test_deleting_a_contact_keeps_the_opportunity(
    opportunity: Opportunity, contact: Contact
) -> None:
    """The same reasoning as the source: the opportunity outlives the person."""
    opportunity.contact = contact
    opportunity.save()

    contact.delete()
    opportunity.refresh_from_db()

    assert opportunity.contact is None


def test_step_defaults(opportunity: Opportunity, state: State) -> None:
    """A step defaults to the GAS app's wording, with no time and no contacts."""
    step = Step.objects.create(opportunity=opportunity, state=state, date=dt.date(2026, 1, 5))

    assert step.title == "Applied via site"
    assert step.time is None
    assert step.comments == ""
    assert list(step.contacts.all()) == []


def test_a_step_keeps_several_contacts(
    opportunity: Opportunity, state: State, contact: Contact
) -> None:
    """A technical interview often involves more than one person."""
    step = Step.objects.create(opportunity=opportunity, state=state, date=dt.date(2026, 1, 5))
    second = Contact.objects.create(name="Grace Hopper")
    step.contacts.add(contact, second)

    assert step.contacts.count() == 2


# @openspec opportunities#steps-and-notes
def test_deleting_an_opportunity_deletes_its_steps(opportunity: Opportunity, state: State) -> None:
    """A step has no meaning without its opportunity."""
    Step.objects.create(opportunity=opportunity, state=state, date=dt.date(2026, 1, 5))

    opportunity.delete()

    assert Step.objects.count() == 0


# @openspec states#state-in-use
def test_deleting_a_state_in_use_is_protected(opportunity: Opportunity, state: State) -> None:
    """Deleting a state would strip the meaning off every step in it."""
    Step.objects.create(opportunity=opportunity, state=state, date=dt.date(2026, 1, 5))

    with pytest.raises(ProtectedError):
        state.delete()


def test_live_excludes_archived_opportunities(opportunity: Opportunity, company: Company) -> None:
    """The board shows live opportunities only."""
    archived = Opportunity.objects.create(
        company=company,
        title="Backend Engineer",
        date=dt.date(2026, 1, 2),
        archived_at=timezone.now(),
    )

    live = Opportunity.objects.live()

    assert list(live) == [opportunity]
    assert archived not in live


def test_archived_lists_only_archived_opportunities(
    opportunity: Opportunity, company: Company
) -> None:
    """Archiving is reversible and nothing is deleted, so both sides are queryable."""
    archived = Opportunity.objects.create(
        company=company,
        title="Backend Engineer",
        date=dt.date(2026, 1, 2),
        archived_at=timezone.now(),
    )

    assert list(Opportunity.objects.archived()) == [archived]
    assert opportunity not in Opportunity.objects.archived()


def test_models_are_readable_in_the_admin(
    opportunity: Opportunity, state: State, contact: Contact
) -> None:
    """The admin is the CRUD backdoor, so every row has to name itself."""
    step = Step.objects.create(opportunity=opportunity, state=state, date=dt.date(2026, 1, 5))
    sector = Sector.objects.create(name="Robotics")
    source = Source.objects.create(name="Careers page")

    assert str(opportunity.company) == "Acme"
    assert str(opportunity) == "Staff Software Engineer at Acme"
    assert str(State.objects.get(slug="going-well")) == "Going Well"
    # UNREMARKABLE prints nothing on a card, so the slug has to name it here.
    assert str(state) == "unremarkable"
    assert str(step) == "unremarkable on 2026-01-05"
    assert str(sector) == "Robotics"
    assert str(source) == "Careers page"
    assert str(contact) == "Ada Lovelace"


def test_a_note_belongs_to_an_opportunity(opportunity: Opportunity) -> None:
    """A remark on an application — "not sure about this" — as its own row, not prose."""
    note = Note.objects.create(opportunity=opportunity, body="Not sure about this one")

    assert note.created_at is not None
    assert list(opportunity.notes.all()) == [note]
    assert str(note) == "Not sure about this one"


def test_a_notes_timestamp_can_be_written(opportunity: Opportunity) -> None:
    """`auto_now_add` would make the seed's fixed dates unwritable (`jobs/demo.py`)."""
    written = dt.datetime(2026, 2, 1, 9, 30, tzinfo=dt.UTC)

    note = Note.objects.create(opportunity=opportunity, body="Chased them", created_at=written)

    assert note.created_at == written


# @openspec opportunities#steps-and-notes
def test_deleting_an_opportunity_takes_its_notes(opportunity: Opportunity) -> None:
    """A note says nothing away from the application it was written on."""
    Note.objects.create(opportunity=opportunity, body="Nice people, vague about money")

    opportunity.delete()

    assert Note.objects.count() == 0


# @openspec notes#three-notes
def test_ordered_notes_puts_the_newest_at_the_top(opportunity: Opportunity) -> None:
    """The board reads `ordered_notes`, so the rule cannot drift into a template."""
    for day, body in ((2, "applied on a whim"), (28, "still nothing"), (14, "recruiter called")):
        Note.objects.create(
            opportunity=opportunity,
            body=body,
            created_at=dt.datetime(2026, 2, day, 9, 0, tzinfo=dt.UTC),
        )

    assert [note.body for note in opportunity.ordered_notes] == [
        "still nothing",
        "recruiter called",
        "applied on a whim",
    ]
