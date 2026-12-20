# Demo: build the Digital Activation & Onboarding journey in Pega CDH, end to end

This prompt builds one complete journey from the catalog: **Digital Activation & Onboarding**. It covers the first weeks of a new customer.

| Stage | Actions | Engagement rules |
|---|---|---|
| Awareness | Welcome + App Download | Eligibility, suitability |
| Activation | eKYC Completion Nudge, First QR Payment Incentive | Eligibility, applicability, suitability |
| Consideration | Bill Pay & Auto-Debit, Salary Credit Setup | Eligibility, applicability, suitability |
| Decision (end stage) | 30-Day Health Check | Eligibility, applicability, suitability |
| Decision (end stage) | Primary Bank Milestone | Eligibility |

The rules show most of what CDH can do: true/false fields, numbers, dates, lists, conditions on accounts, and mixed *and / or* logic.

Every action also gets a web treatment. Everything is set to **Never**, so no customer is offered anything.

For all 21 journeys, use `Instellars_CDH_New_Customer_Setup_PROMPT.md` instead.

## How to use this file

1. Put these three files in one folder:
   - `Instellars_CDH_Demo_Onboarding_PROMPT.md` (this file)
   - `Instellars_Pega_CDH_MLP_Guidance.md` (how each Pega screen works)
   - `Instellars_CDH_Journey_Catalog.json` (the content)
2. Fill in **Demo settings** below.
3. Open the folder in Claude Code in the Claude desktop app, then send:

   ```text
   Read Instellars_CDH_Demo_Onboarding_PROMPT.md and carry it out.
   ```

4. Sign in to Pega yourself when asked.

**Rehearse once before you show it.** Use the same application, and note how long it takes. Then use a new `DEMO_PREFIX` for the real demo.

Never put passwords, API keys or customer data in this file.

## Demo settings

```text
PEGA_URL:             <https://host, without /prweb>
PEGA_VERSION:         25.1                      # 24.2 | 25.1 | 26.1
APPLICATION:          IREA 01.01.01
RULESET:              IREA-Artifacts 01-01-01   # where changes must be saved
BRANCH:               [No branch]

DEMO_PREFIX:          Demo     # added in front of every new name. Required in IREA, where the original journey already exists
DEMO_SIZE:            full     # full = all 7 actions; short = 4 actions, one per stage; one = Welcome + App Download only
PAUSE_AFTER_FIRST:    yes      # yes = stop once to show the first finished action; no = build everything after the plan is approved
KYC_RULES:            leave_out  # leave_out | relevant_record | skip. KYCStatus can't be picked for every rule in IREA yet, see "The KYCStatus field"
```

With `short`, build these actions only: Welcome + App Download, First QR Payment Incentive, Bill Pay & Auto-Debit and 30-Day Health Check.
None of them uses `KYCStatus` or a condition on accounts.

With `one`, build Welcome + App Download only, and still create all four stages. It shows the whole process once (journey, action,
treatment, rules, stage). The other actions follow the same steps.

---

## Instructions for Claude

You are giving a live demo. Build the journey **Digital Activation & Onboarding** from the catalog in the Pega application above.

Read the guidance file in full, and in the catalog: `about`, this journey, and the `ruleWarnings` and `ruleFields` that concern its actions. The
guidance file is the authority on how to use each screen. Take all names, stages and rules from the catalog, not from the table above.

People are watching. Before each step, say in one short sentence what you are about to build. After it, say what is finished. Keep
technical details for the final report.

### Rules that always apply

- **Development only.** The portal header must show the right application and a development environment. If it doesn't, stop.
- **The user signs in.** Never ask for, enter or store a password.
- **Every action and treatment is created as Never.** Never switch one to Always. The journey itself is created as Always, which has no
  effect while its actions are Never.
- **Make changes in the CDH portal only.** Use the Infinity Authoring plugin only to read and check. Never use its `create-rule` or `update-rule`.
- **Never change or delete anything that already exists.** The original IREA journey and its actions stay exactly as they are.
- **Web only.** Leave out the push, mobile, SMS, WhatsApp and call center treatments of the catalog.
- **Never build part of a rule** without approval. If a condition can't be built as approved, discard the change to that rule and ask.
- **Stop and ask** if the ruleset, the branch or a screen differs from the settings or the guidance file.
- **Report only what you checked.**

### Names

Put `DEMO_PREFIX` and a space in front of the name of the journey, every action and every treatment. Stage names stay the same. With the
prefix `Demo`:

| Item | Name |
|---|---|
| Journey | `Demo Digital Activation & Onboarding` |
| Action | `Demo Welcome + App Download` |
| Web treatment | `Demo WelcomeAppDownload` (prefix + the name in `webTreatments`) |

If the prefix is empty, use the catalog names. That is only possible in an application that doesn't have this journey yet.

### The KYCStatus field

The rules of eKYC Completion Nudge use `KYCStatus`. The field exists in IREA, but on 2026-12-17 it could be picked in
applicability rules only. This action needs it in eligibility and suitability, so those two categories are missing. Follow `KYC_RULES`:

- **`leave_out`:** in the demo copy only, leave out the two conditions on `KYCStatus`. Eligibility keeps the accounts condition, and
  suitability keeps *IsFraudCaseOpen is false*. Show this in the plan, and say in the report that this action differs from the catalog.
- **`relevant_record`:** before the demo, the user adds the categories Eligibility and Suitability to the relevant record `KYCStatus` in Dev
  Studio, then signs in again (see *Add missing customer and account fields*, step 3, in the guidance file). Then build the catalog rules as they are. If the field still isn't in the list, stop and ask.
- **`skip`:** build no rules for this action, and report it as **rules incomplete**.

### Known oddities in the rules

The catalog lists `ruleWarnings` for some of these actions. Build the rules as they are in the catalog, and name the warnings in the plan:

- **Welcome + App Download:** targets customers without the app, but requires onboarding through the app.
- **Bill Pay & Auto-Debit:** shows only on day 21. The last login is *more* than 30 days ago, probably the wrong way round.
- **Salary Credit Setup:** targets customers without a recent salary credit, but requires the salary credit flag. The excluded segments
  don't exist in the IREA data.
- **30-Day Health Check:** shows only on day 30.

### Step 1: Check, without changing anything

1. Check the settings. If any are blank or still in `<angle brackets>`, ask for all of them in one message.
2. Connect the plugin as described in phase 1, step 3 of `Instellars_CDH_New_Customer_Setup_PROMPT.md` if that file is there. Otherwise confirm with
   `get-application` that it is on the right application. Ask before you change any plugin setting. If it can't be used, carry on with
   on-screen checks and say so.
3. Ask the user to sign in at `<PEGA_URL>/prweb/app/<application name>`. Then open the CDH portal yourself **in a new tab of the same
   browser**, with the address in the guidance file (*Open the Customer Decision Hub portal*). Never use Launch Portal or Preview App: they open a popup.
4. Check that none of the new names exist yet: journey, actions and web treatments. If one does, suggest another prefix, such as `Demo2`.
5. Check that the **web** channel is active, and that these groups exist: Engage / Onboarding Support and Nurture /
   Celebrate and Nurture. List what is missing in the plan. Create a missing group only if the user approves the plan.
6. Check that the customer fields of the rules exist, and their types (listed in `ruleFields`): `AppInstalled`, `AutoDebitCount`, `BillerCount`,
   `DigitalTransactionsPerMonth`, `IsFinanciallyVulnerable`, `IsFraudCaseOpen`, `IsInActiveComplaint`, `IsInResilienceJourney`, `KYCStatus`,
   `LastAppLoginDate`, `LastSalaryCreditDate`, `OnboardingChannel`, `QRPaymentsIn30Days`, `RelationshipLengthDays`, `SalaryCreditCount6M`,
   `SalaryCreditorFlag` and `Segment`. Also check the three When rules in the account class: `AccountsCondition_2`, `AccountsCondition_3` and
   `IsAccountActive`. Compare them with `namedConditions`.
   If one is missing, don't create it in the demo. Ask whether to leave out the rules of the actions that use it.
7. With the plugin, save "before" copies of `JourneyStages`, `JourneyActions`, `WebTreatments`, `OfferTreatmentsJoin`, and the `_E_`, `_A_` and `_S_`
   filter rules of the two groups (`NBA_<Issue>_<Group>_..._Customer`).

**Check the field list before building anything.** Open any action's **Engagement policy** tab in the portal, or ask the user to, and
read the field list for **each** of the three rule types: they can differ. Compare it with every field the demo rules use. If one is missing,
list it in the plan with the fix: add the rule's category to its relevant record in Dev Studio, then the user signs out and in. In IREA,
`AppInstalled`, `DigitalTransactionsPerMonth`, `AutoDebitCount` and `SalaryCreditorFlag` needed this on 2026-12-17. Cancel without saving.
After the new sign-in, check in Dev Studio that the categories are still on each relevant record: on 2026-12-17 the dialog showed them,
but they hadn't been stored. They had to be added again on 2026-12-20, and after one more sign-in they stayed and the fields could be picked.

### Step 2: Show the plan and get one yes

Show one page:

- The application, environment, ruleset and branch. Say clearly that changes don't go into a branch, if that is the case.
- A table: stage, action, issue and group, web treatment, and the number of rule conditions.
- The full rules of the actions that have them, in plain words, with the choice from *The KYCStatus field*.
- The texts: the action's Description and Benefits are the catalog texts. In IREA they only repeat the name. Say so.
- That everything will be set to Never.

Ask for one approval to create, save and check in exactly this. Don't change anything before a clear yes.

### Step 3: Create the journey and its stages

Follow steps 1 to 4 of **Create a customer journey** in the guidance file:

1. Add the journey with **All issues / All groups** and availability **Always**.
2. Add the stages Awareness, Activation and Consideration. Then **rename** the Complete stage to Decision. Don't add it as an
   extra stage, and don't delete Complete.
3. Check the names and the order, then select **Save** once. It can take up to a minute.

### Step 4: Build the first action completely

Use **Welcome + App Download**. It is short, and shows a treatment, a true/false field, a number and a text.

1. Create the action in its issue and group, with no branch. Fill in Description and Benefits, set Availability to **Never**, and save.
2. Check it out. On the **Treatments** tab, create the web treatment, set to **Never**. Add it and apply.
3. On the **Engagement policy** tab, add the approved rules. Follow **Set eligibility, applicability and
   suitability rules** in the guidance file. Pick fields by their data name in the catalog, not only by their label.
   If a field isn't in the list, stop and ask: it needs a **relevant record** with the right category in Dev Studio, and then a new sign-in.
   After picking a field, check the name shown in the condition. The list can pick the row next to the one you meant: in the rehearsal,
   it picked *Number of dependents* instead of `OnboardingChannel`. The search box above the list doesn't filter it.
4. Save, then check in with the comment `Instellars demo`.
5. Read the saved rules back with the plugin. Compare every field, comparison, value and the logic with the plan. The screen may show no
   conditions right after check-in: wait a moment, or open the action again.

With `DEMO_SIZE` one, go on to step 6 after this action.

If `PAUSE_AFTER_FIRST` is yes, show the finished action and its rules, and wait until the user says to continue.

### Step 5: Build the other actions

Do the same for each remaining action, in stage order. Build only the rule types the catalog has for that action. Say in one line when each
action is finished. Take extra care with these:

- **Bill Pay & Auto-Debit** and **Salary Credit Setup** mix *and / or*. Add the rows in the order E1 to E4, then enter the logic with
  **Use advanced logic**.
- **Conditions on accounts** start at `>= 1`. Primary Bank Milestone needs `>= 2`.
- **Segment** is *not in list* `Pensioner`, `Student`. Type the values without quotes.

### Step 6: Attach the actions to the stages

Follow step 6 of **Create a customer journey**, part *Add the action to a stage*. The journey was created with All issues / All groups, so in
**Business structure** it is under **All issues → All groups**, not under an action's group. Select **Expand All** if you can't see it.
In **Add/remove actions**, search for the action by name: actions from both groups can be added there. Save once when every stage has its actions.

### Step 7: Check everything

Compare with the "before" copies:

| Rule | Expected with 7 actions | Expected with 4 actions | Expected with 1 action |
|---|---|---|---|
| `JourneyStages` | 4 new rows, in the right order, the last one stored as `Complete` | 4 | 4 |
| `JourneyActions` | 7 new rows, each in the right stage | 4 | 1 (Awareness) |
| `WebTreatments` | 7 new rows, all Never | 4 | 1 |
| `OfferTreatmentsJoin` | 7 new rows, channel Web | 4 | 1 |
| `NBA_..._E_Customer`, `_A_Customer`, `_S_Customer` | The approved conditions: eligibility for 7 actions, applicability for 5, suitability for 6 | Eligibility 4, applicability 3, suitability 4 | Eligibility 1, applicability 0, suitability 1 (Onboarding Support filters only) |

- Every row that was there before must still be there, with the same content. New timestamps on existing journeys are normal.
- Also confirm that each new action is Never, and in the right issue, group and ruleset.
- If anything else changed, stop and tell the user. Don't try to repair it.

### Step 8: Show the result

1. Open the new journey in the portal, so that the audience sees the stages with their actions.
2. Give a short summary: one table with stage, action, web treatment, rules and result. Then say what was checked, and what wasn't.
3. Say clearly that everything is set to Never, and that nobody has tested which customers pass the rules.
4. List the real identifiers Pega created. They are needed to clean up later.

## After the demo

Nothing has to be removed: everything is at Never. For the next demo, use a new prefix.

If you want to clean up, ask Claude to list the demo items first, then approve the deletion by name. Remove them in this order: the actions
from the journey, the rules and treatments from the actions, the actions and treatments, then the journey. Instellars hasn't tested this, so
remove one action first and check the result.
