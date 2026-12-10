"""Regression corpus for Job Detective.

Scam listings must raise the named warning. Legitimate listings that use
similar words must not raise any high or moderate warning. Add a case here
whenever a rule changes.
"""
import pytest

from jobcat.detective_rules import DETECTIVE_RULES
from jobcat.job_detective import analyze_job
from jobcat.preference_catalog import DEALBREAKERS


def rule_ids(text):
    return {finding["rule_id"] for finding in analyze_job(text)["findings"]}


def serious(text):
    return {
        finding["rule_id"]
        for finding in analyze_job(text)["findings"]
        if finding["severity"] in ("high", "moderate")
    }


SCAMS = [
    ("upfront_payment", "Remote data entry. A one-time $85 onboarding fee is required for your starter kit."),
    ("upfront_payment", "You must pay for training materials before your first shift."),
    ("upfront_payment", "Buy your laptop from our approved vendor before day one."),
    ("financial_transfer", "We will mail you a check to buy your home office equipment from our vendor."),
    ("financial_transfer", "Deposit the check and send the remainder via Zelle to our supplier."),
    ("sensitive_information", "To get started, send us your SSN and a photo of your driver's license."),
    ("sensitive_information", "Provide your bank account and routing number before the interview."),
    ("off_platform_interview", "Interviews are conducted via Telegram text chat only."),
    ("off_platform_interview", "Add our hiring manager on WhatsApp to begin."),
    ("gift_cards", "Your first task is to purchase gift cards for our clients and send us the codes."),
    ("crypto_payment", "Get paid in USDT every Friday."),
    ("income_promises", "Earn $500 per day from your phone, no experience required!"),
    ("reshipping", "Package reshipping coordinator wanted."),
    ("reshipping", "Receive packages at your home, relabel them and forward them overseas."),
    ("personal_email_contact", "Apply by emailing our HR director at hiring.acme@gmail.com."),
    ("urgency", "You must respond within 24 hours or the position goes to someone else."),
    ("unpaid_trial", "Candidates complete an unpaid trial shift on Saturday."),
    ("mandatory_overtime", "Mandatory overtime during the holiday season."),
    ("income_promises", "Home Based Payroll Data Entry Clerk Position - Earn $100-$200 Daily"),
    ("home_clerical_role", "Work from home as a typist. Flexible hours."),
    ("urgency", "We are urgently hiring administrative assistants."),
]


@pytest.mark.parametrize("expected, text", SCAMS)
def test_scam_wording_is_flagged(expected, text):
    assert expected in rule_ids(text)


LEGITIMATE = [
    "Retail Sales Associate. Help customers purchase gift cards at the register. $16/hour, paid time off.",
    "Shipping and Receiving Clerk. Receive packages at our warehouse dock and reship damaged orders.",
    "Staff Accountant. Reconcile accounts and send the balance report to the controller each month.",
    "HR Coordinator. After an offer is accepted, collect each new hire's Social Security number and bank account details for direct deposit before their start date.",
    "Backend Engineer at a regulated exchange. Build systems that settle bitcoin and USDT transfers for customers. $160,000-$190,000.",
    "Delivery driver. Earn $1,000 a week working 40 hours with a company vehicle.",
    "We will mail you a check for any final wages owed if you leave the company.",
    "All interviews are held by video call. Recruiters contact you from an @lantern.example address.",
    "There is no application fee. We will never ask you to pay for training or equipment.",
    "Trust and Safety Analyst. Review reports of scams that ask applicants to pay fees or share bank details.",
    "Overtime is paid at time and a half when needed. Paid trial week at full rate.",
    "Payroll Specialist, hybrid. Run bi-weekly payroll for 400 employees. $58,000-$66,000 a year.",
    "Remote Customer Support Associate. $19 an hour, full benefits, paid training.",
    "Data entry is a small part of this office manager role. Urgent care clinic in Austin.",
]


@pytest.mark.parametrize("text", LEGITIMATE)
def test_legitimate_listing_has_no_serious_warning(text):
    assert serious(text) == set()


@pytest.mark.parametrize("text, flagged", [
    ("We will never ask you to pay a training fee.", False),
    ("No application fee. You will never pay a training fee.", False),
    ("No interview needed, just pay a training fee to start.", True),
    ("There is no need to wait: pay the registration fee today.", True),
    ("You do not need a degree but you must pay a registration fee.", True),
])
def test_negation_stays_in_its_own_clause(text, flagged):
    assert ("upfront_payment" in rule_ids(text)) is flagged


def test_every_rule_has_a_kind():
    from jobcat.detective_rules import RULE_KINDS

    for rule in DETECTIVE_RULES:
        assert rule["kind"] in RULE_KINDS, rule["id"]


def test_every_dealbreaker_can_be_detected():
    detectable = {rule["id"] for rule in DETECTIVE_RULES} | {"unclear_compensation"}
    assert set(DEALBREAKERS) <= detectable


@pytest.mark.parametrize("text", ["a." * 100_000, "x+.-" * 50_000, "no experience needed $" * 9_000])
def test_adversarial_long_input_stays_fast(text):
    import time

    started = time.perf_counter()
    analyze_job(text)
    assert time.perf_counter() - started < 2
