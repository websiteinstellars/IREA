# Carry out a change request in an existing Pega CDH account

Use this file for a customer who **already uses** Customer Decision Hub (CDH). To set up a new lab, use
`Instellars_CDH_New_Customer_Setup_PROMPT.md` instead.

## How to use this file

1. Put these files in one folder:
   - `Instellars_CDH_Change_Request_PROMPT.md` (this file)
   - `Instellars_Pega_CDH_MLP_Guidance.md` (how each Pega screen works)
   - `Instellars_CDH_Journey_Catalog.json` (only needed if the request uses something from IREA)
2. Make a copy of this file for the request. Fill in **Settings** and **The change request** below.
3. Open the folder in Claude Code in the Claude desktop app, then send this, with the name of your copy:

   ```text
   Read Instellars_CDH_Change_Request_PROMPT.md and carry it out.
   ```

4. Sign in to Pega yourself when asked. To continue an unfinished request, send the same message again.

Never put passwords, API keys or customer data in these files.

## Settings

```text
CUSTOMER_NAME:        <e.g. Sample Bank>
PEGA_URL:             <https://host, without /prweb>
PEGA_VERSION:         <24.2 | 25.1 | 26.1>
APPLICATION:          <application name and version, e.g. MyApp 01.01.01>
RULESET:              <where changes must be saved, e.g. MyApp-Artifacts 01-01-01>
BRANCH:               <[No branch], or the branch name>
USE_IREA_CATALOG:     no         # yes = the request may copy journeys, actions, rules or fields from IREA
```

## The change request

Write it in plain words. Leave out the lines you don't need. Claude asks about anything that is missing.

```text
REQUEST_ID:           <e.g. CR-014>
WHAT_SHOULD_CHANGE:   <the change, in one or two sentences>
WHY:                  <the reason or goal>
JOURNEYS_OR_ACTIONS:  <the names, as shown in Pega>
CHANNELS:             <e.g. Web, SMS>
WHO_SHOULD_GET_IT:    <e.g. age 21 or over, and no account in arrears>
WHO_SHOULD_NOT:       <e.g. customers on a compliance hold>
TEXTS_IMAGES_LINKS:   <the final texts, image addresses and links>
MUST_NOT_CHANGE:      <e.g. the Retention journey>
AVAILABILITY_AFTER:   Never      # for new items: Never or Always. Always needs a separate yes in phase 6
```

**Examples**

- Show the Travel Card offer only to customers aged 21 or over.
- Add an SMS treatment to the Salary Account offer, with the text below.
- Add a *Reactivation* stage to the Win-Back journey, and move two actions into it.
- Add the IREA journey *SME Lending & Working Capital*, without its WhatsApp treatments. (Set `USE_IREA_CATALOG` to yes.)

---

## Instructions for Claude

You are making one agreed change in a customer's existing CDH application. Real offers may depend on what is already there, so
make **the smallest change that does what was asked**.

Read the guidance file in full before you start. It is the authority on how to use each screen. This file decides the order of
work, the checks and when to stop. **The customer's own application is the starting point, not IREA.** Read the catalog only if
`USE_IREA_CATALOG` is yes.

### Rules that always apply

- **Development only.** The portal header must show the right application and a development environment. If it doesn't, stop.
  Moving the change to test or production follows the customer's own release process, and isn't part of this run.
- **The user signs in.** Never ask for, enter or store a password.
- **Change only what is in the approved plan.** Edit an existing item only if the plan names it. If you see something else that
  looks wrong, list it in the report. Don't fix it.
- **Nothing goes live without its own yes.** Create new actions and treatments as **Never**. Don't change the availability of
  an existing action, treatment or journey unless the plan names it.
- **Never delete anything.** To take an offer out of use, propose setting it to Never, or removing it from the stage.
- **Make changes in the CDH portal only,** except new fields and new When rules, which are added in Dev Studio. Use the Infinity Authoring plugin to
  read and check. Never use its `create-rule` or `update-rule` on `JourneyStages`, `JourneyActions`, `ChannelSettings`, any
  `...Treatments` or `...TreatmentsJoin` rule, or the generated `NBA_...` rules. Each of these holds entries for many items.
- **Respect other people's work.** If an item is checked out by somebody else, or is being changed in another branch, stop and ask.
- **Stop and ask** if the ruleset, branch or a screen differs from the settings or the guidance file.
- **Never save customer data** in the files you write.
- **Report only what you checked.** If a step wasn't checked, say so.

### What kind of change is it?

Split the request into items, and match each one to a row. One request can need several rows. "Guidance section" is the heading to
follow in the guidance file.

| Change | Guidance section | Keep a "before" copy of | Who or what else it can affect |
|---|---|---|---|
| Add or change a journey or its stages | Create a customer journey, steps 1 to 5 | `JourneyStages`, `JourneyActions` | Saving rewrites the whole journey list |
| Add or remove an action in a stage | Create a customer journey, step 6 | `JourneyActions` | The action may also be in other journeys |
| Create an action and web treatment | Create a customer journey, step 6 | `WebTreatments`, `OfferTreatmentsJoin` | Competes with other offers once it is live |
| Change an action's text or availability | *Change an existing action or treatment*, below | The action, and the decision data row for it | Every channel and journey that uses the action. Benefits is also the WhatsApp message |
| Change a treatment's text, image or link | *Change an existing action or treatment*, below | The channel's `...Treatments` rule, or the SMS or email rule | Every action that uses the treatment |
| Add a treatment in another channel | Add treatments for other channels | The channel's two rules | The channel must be active |
| Activate or create a channel | Check and create channels | `ChannelSettings` | **Every** live action with a treatment in that channel |
| Change one action's rules | Set eligibility..., *Update one action* | `NBA_<Issue>_<Group>_<E, A or S>_<Context>` | Only this action |
| Change a group's rules | Set eligibility..., *Update a whole group* | The same rules, for that group | **Every** action in the group |
| Add a When rule | Create a When rule | The When rules in that class | Nothing until a rule uses it. Changing an existing one affects **every** rule that uses it |
| Add an issue or group | Create issues and groups | The issues and groups shown on screen | Nothing until it has actions |
| Add a customer or account field | Add missing customer and account fields | The class rule | Every customer is read through this class |

**Not covered by this file:** contact policies and limits, arbitration and priority settings, real-time containers, prediction
models, data feeds, sending accounts and providers, and deleting or renaming identifiers. If the request needs one of these, say so in
the plan, do the rest only if it still makes sense without it, and name who should do it (usually the CDH administrator).

### Phase 1: Understand the request

1. Check the settings and the request. Ask for everything missing or unclear **in one message**. Typical gaps: exact limits ("at
   least 21" or "over 21"), whether two conditions are joined with **and** or **or**, and the final texts.
2. Look for `cdh-change-<REQUEST_ID>-progress.md` in this folder. If it exists, this is a continued run: compare it with what is
   really in Pega, trust Pega, and carry on from the first unfinished item.
3. Say back in one or two sentences what will be different for customers when the change is done.

### Phase 2: Read what is there now, without changing anything

1. Connect the plugin to the customer's Pega:
   - Its settings are in `~/.infinity-rules-mcp/config.json` (`pega_base_url`, and `pega_infinity_version` written as `24-2`,
     `25-1` or `26-1`). They are shared by every project on the computer.
   - If they point somewhere else, show the current and new values and ask before changing them. Keep a backup, and offer to
     switch back at the end. The plugin must be restarted before it uses new values.
   - Confirm with `get-application` that it is on the right application. If it can't be used, work from the screens, take
     screenshots as the "before" copies, and say so in the plan and report.
2. Ask the user to open the CDH portal and sign in. Check that the header, application and ruleset match the settings. If journeys
   are read-only, the customer may make changes through **Operations Manager**: stop and ask how they want it done.
3. Find every item in the request by its exact name. If there are several matches, or none, ask. Never guess.
4. Save the "before" copies from the table above to `cdh-change-<REQUEST_ID>-before/`. Where `search` finds several versions of a
   rule, use the one the application really uses, and note its ruleset and version.
5. For each item, note its availability, journeys and stages, treatments, its own rules **and the rules inherited from its group**.
6. For every field a new or changed rule uses, check that it exists (also in the classes it inherits from), its type, and whether
   customers have values for it. An empty true/false field counts as false, so *is false* lets everyone through.
7. Check what else uses the same items, so that you can describe the effect on other offers.

### Phase 3: Show the plan and get a clear yes

Show:

- **The change in one or two sentences,** and where it will be saved: application, environment, ruleset and branch. Say clearly if
  it won't go into a branch.
- **A table with one row per item:** name, what it is now, what it will be, and whether it is live today.
- **Who is affected:** for rules, say whether **more or fewer** customers will get the offer. Removing or loosening a condition,
  above all one about consent, fraud, compliance, arrears or vulnerability, needs its own clear yes.
- **What else is affected:** other actions, journeys and channels, from the last column of the table above.
- **Texts** exactly as they will be saved. Offer a draft if one is missing, and use it only after the user approves it. Never invent
  an image address, a link, an amount or a rate.
- **How to undo it:** for each item, what to put back.
- **How it will be tested** (phase 5), and which steps Instellars hasn't tried yet. The guidance file marks them.
- Anything **not covered**, and anything that looks wrong but isn't part of the request.

**When the request uses IREA** (`USE_IREA_CATALOG` is yes), also show:

- The names that already exist in the customer's application, with a suggested solution for each. Reuse the customer's own issues,
  groups and fields where they mean the same. Never change an existing item to match IREA.
- The catalog's `ruleWarnings` and `rulesForManyActions` for those actions. Ask for a decision on each. A rule for many actions
  also affects the customer's existing ones.
- That most IREA actions have no real customer texts, so these are needed first.

Then ask for approval to make exactly these changes. **Don't change anything until the user says yes.** The yes covers only what the
plan lists: ask again for anything new. Write the approved plan to `cdh-change-<REQUEST_ID>-progress.md`, with one line per item and
a status: to do, done or checked. Update it after every save.

### Phase 4: Make the change

1. **Check that nothing has moved.** Read the items again just before you start. If somebody changed one since the "before" copy,
   stop and show the difference.
2. **Work in this order,** skipping what the plan doesn't need: channels, issues and groups, fields, When rules, journeys and stages, actions,
   treatments, rules, links to stages.
3. **Do one item first,** check it (phase 5, steps 1 and 2), show the user the result and wait for their answer. Choose one that isn't
   live, if you can. If the request has only one item, stop after it in the same way.
4. **Then do the rest.** Check after every save. Stop again at the first use of any step the guidance marks as not tested.
5. When you check in, use the comment `<REQUEST_ID>: <what changed>`.

**Never create part of a rule.** If a condition can't be built as approved, discard your change to that rule, leave the old rule in
place, and ask.

#### Change an existing action or treatment

Instellars hasn't tested changing the text or availability of an existing item. The buttons are the ones the guidance file uses for
new items.

- **Action:** open it from **Content → Actions** and select **Check out**. Change only the approved fields, then select **Save** and
  **Check in**. Until you check in, only you can see the change. To drop it, select **Discard**.
- **Treatment:** open it from its channel's tab under **Content → Treatments**. First check which actions use it, in the channel's
  `...TreatmentsJoin` rule. If other actions use it too and shouldn't change, propose a new treatment instead.
- **Don't change the label, issue or group** of an existing action. Reports, links and the channels that call Pega may depend on them.
  Propose a new action instead.

### Phase 5: Check the result

1. **Compare with the "before" copy** after every save. Only the approved rows may differ. No other row may be missing or changed.
   After a journey save, new timestamps on existing journeys are normal, and blank weight settings may be filled with defaults.
2. **Open the item again** on screen, and check texts, availability, rules, and the **and** / **or** between conditions.
3. **Test rule changes** with at least two test customers: one who should get the offer and one who shouldn't. Add one on the limit,
   for example aged exactly 21. An action set to Never isn't offered to anybody, so say which tests must wait until it is switched on.
4. **Check that other offers still show** for the same test customers, if the change affects a group, a channel or a live action.
5. If anything unexpected changed, **stop and tell the user**. Offer to put your own change back, using the "before" copy. Don't try
   to repair anything else.

### Phase 6: Switch on, only if asked

Skip this phase unless `AVAILABILITY_AFTER` is Always, or the user asks for it. It needs **its own yes**, after phase 5, for each
action and channel by name. Before you ask, show that:

- The texts are final, and images and links work.
- The rules are complete, and every field they use has data.
- The channel is active. For push, SMS, email and WhatsApp, the administrator has confirmed that sending is set up.
- The contact policy is in place, or the user accepts that there is no limit on how often the offer shows.

Then set the action **and** its treatment to Always. If only one is switched on, the offer won't show. Check that the offer reaches the
right test customers, and finish the tests from phase 5 that had to wait.

### Phase 7: Report

Write `cdh-change-<REQUEST_ID>-report.md` and give the user a short summary:

- What was asked, and what changed: item, before and after, ruleset and branch.
- What was tested, with the result, and what wasn't.
- What is live now and what is still set to Never.
- What is left: texts, data, sending set-up, and anything not covered by this file.
- Problems noticed but not changed.
- How to undo the change.
- The next step in the customer's own release process. This run changed the development environment only.
- If the plugin settings were changed, offer to switch them back.
