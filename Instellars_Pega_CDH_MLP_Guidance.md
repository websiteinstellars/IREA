---
name: pega-cdh-mlp-instellars
description: Guidance for configuring the Instellars Pega Customer Decision Hub (CDH) MLP. Use when someone wants to check, activate or create channels, to add business issues or groups, or to create, name, stage, verify or troubleshoot a customer journey, create an action or a treatment (web, mobile, push, SMS, WhatsApp, email or call center), add missing customer or account fields, or set eligibility, applicability or suitability rules in Pega CDH Next-Best-Action Designer.
---

# Instellars Pega CDH MLP: configuration guidance

This guide is for anyone setting up customer journeys, actions and engagement rules in their own Pega Customer Decision Hub
(CDH) application, with or without an AI assistant. Replace anything in `<angle brackets>` with your own values.

**Topics covered:**

- [Open the Customer Decision Hub portal](#open-the-customer-decision-hub-portal)
- [Check and create channels](#check-and-create-channels)
- [Create issues and groups](#create-issues-and-groups)
- [Create a customer journey](#create-a-customer-journey)
- [Add treatments for other channels](#add-treatments-for-other-channels)
- [Add missing customer and account fields](#add-missing-customer-and-account-fields)
- [Create a When rule](#create-a-when-rule)
- [Add a date period](#add-a-date-period)
- [Set eligibility, applicability and suitability rules](#set-eligibility-applicability-and-suitability-rules)

**Tested on:** Pega Infinity 26.1.1, Customer Decision Hub '26, December 2026. Labels may differ in other versions.
*Check and create channels* and *Create issues and groups* were only viewed, on Infinity 25.1.
*Add treatments for other channels* was tested for mobile on Infinity 25.1. The other channels there were only viewed.
*Add missing customer and account fields* follows Pega's own instructions and hasn't been tried.
*Create a When rule* was tried with one simple condition on Infinity 25.1.
*Add a date period* was read from IREA and hasn't been tried.

---

## Open the Customer Decision Hub portal

Open the portal in a **new browser tab** with its own address. Don't use **Launch Portal** or **Preview App** in the studio: they open a
popup, which browsers often block.

1. Sign in at `https://<host>/prweb/app/<APP>`, for example `.../prweb/app/IREA`. You may land in Dev Studio or App Studio. That is fine.
2. Note the application name in the address bar, right after `/prweb/app/`. Use it as `<APP>` below.
3. Open a new tab in the **same browser**, and go to this address. Replace `<host>` and `<APP>`, and keep the rest as it is, on one line:

   ```text
   https://<host>/prweb/app/<APP>/!STANDARD?pyActivity=@baseclass.pzProcessURLInWindow&pyPreActivity=Embed-PortalLayout.RedirectAndRun&ThreadName=OpenPortal_CustomerDecisionHub&Location=pyActivity%3DData-Portal.ShowSelectedPortal%26portal%3DCustomerDecisionHub%26Name%3D%20CustomerDecisionHub%26pzSkinName%3D%26developer%3Dfalse%26ThreadName%3DOpenPortal_CustomerDecisionHub%26launchPortal%3Dtrue&bPurgeTargetThread=true
   ```

4. Check that the portal's left menu appears, with **Next-Best-Action** and **Content**, and that the header shows the right application.

To find an action quickly, type its name in the search box at the top, press Enter and select the result.

> Tested on Infinity 25.1 with the IREA application. Don't shorten the address: with a shorter version the portal opened, but opening an
> action gave an error. If a sign-in page appears, sign in and open the address again. If the portal still doesn't open, check
> that your access group includes it.

---

## Check and create channels

A treatment needs its **channel** to exist and be active. Check this before you create any treatments.

> **Seen, but not tested.** We opened these screens in an Infinity 25.1 application in December 2026 and cancelled without
> saving. Change one channel first and check the result before you do the rest.

### The channels IREA uses

| Name | Identifier | Channel type | Direction |
|---|---|---|---|
| Web | `Web` | Web | Inbound |
| Mobile | `Mobile` | Mobile | Inbound |
| Inbound Call Center | `CallCenter` | Assisted | Inbound |
| Push | `Push` | Push | Outbound |
| SMS | `SMS` | SMS | Outbound |
| Email | `Email` | Email | Outbound |
| WhatsApp | `WhatsApp` | **Other** | **Outbound** |

The first six normally come with CDH. WhatsApp usually has to be created. IREA also has Inbound Retail switched on, but no
journey action uses it.

### Step 1: See what is there

1. Go to **Next-Best-Action → Designer** and select the **Channels** card. *Active channels* shows what is switched on. The names
   may be cut off on a narrow screen.
2. Next to *Don't see your channel?*, select **Configure**. If it isn't shown, select **Edit** first. The *Configurations* page opens
   on its **Channels** tab.
3. Find each channel you need by name **and** direction. Call center exists twice, as inbound and outbound. The status is
   **Active** or **Inactive**.

If everything you need is there and active, stop here.

### Step 2: Activate a channel that is Inactive

1. Select **Edit**, and check the application and ruleset shown next to it.
2. On the channel's row, open the three-dot menu and select **Activate**. The same menu has **Delete**, so check before you click.

> **This affects the whole application.** Existing actions that are available and already have a treatment in that channel may
> start to be offered there. Look for them, and agree the change with the other teams first.

### Step 3: Create a channel that is missing

1. Select **Edit** if you haven't yet, then **Create channel**. The *Create custom channel* window opens.
2. Fill in the form. For WhatsApp:
   - **Name:** `WhatsApp`. Check that the **Identifier** is also `WhatsApp`. The pencil icon changes it.
   - **Description:** `WhatsApp channel`
   - **Channel type:** **Other**
   - **Direction:** **Outbound**. This field appears after you pick the type, and **it starts as Inbound**.
   - **Use treatment processing:** leave it ticked.
3. Select **Submit**. If the new channel shows as Inactive, activate it as in step 2.

### Step 4: Save and check

1. Select **Save** once and wait for the button to change back to **Edit**. To drop your changes, select **Cancel** instead.
2. Open the **Channels** card again and check that the channel is under *Active channels*.
3. Go to **Content → Treatments → Create** and check that the channel is in the *Inbound* or *Outbound* submenu.
4. **Optional rule check:** the list is stored in the decision data rule `ChannelSettings` (class `Data-Decision-Request-Customer`). An
   active channel has `Eligible` = true. In IREA, WhatsApp has `ChannelGroup` Other, `pyDirection` Outbound and `SettingName` WhatsApp.

An active channel can be used for treatments, but it can't send anything by itself. Accounts, providers and connections for push,
SMS, email and WhatsApp are set up separately by your CDH administrator.

---

## Create issues and groups

Every action belongs to an **issue** (the business goal, such as Acquire) and a **group** inside it (such as Lending). They must
exist before you can create the action. They are managed on the **Business structure** tab of the Taxonomy screen.

> **Seen, but not tested.** We opened these windows in an Infinity 25.1 application in December 2026 and cancelled without
> saving. The fields and buttons are confirmed. What happens after **Apply** and **Save** is not, so add one group first and
> check the result before adding the rest.

### Before you start

- Check the list first and add only what is missing. Use the exact spelling and capitals you need.
- Choose names carefully. Pega makes an identifier from the name by removing spaces: `Credit cards` becomes `Creditcards`, and
  `Wealth and Investment` becomes `WealthandInvestment`. Underscores stay: `SME_Cards`. Avoid long dashes (—) and other symbols.
- The advice on access, environment, ruleset and other editors under
  [Create a customer journey](#create-a-customer-journey) applies here too. It is the same screen and the same **Save**.

### Step 1: Open the Business structure

1. In the CDH portal, select **Next-Best-Action → Designer**, then the **Taxonomy** card.
2. Stay on the first tab, **Business structure**. It lists each issue with its groups below it.
3. Select **Edit**. A gear icon appears next to *Business structure*, and a three-dot menu on every row.

### Step 2: Add a missing issue

1. Select the **gear icon**. The *Configure Business Issues* window opens. Issues in use are blue with a check mark. Others are
   grey.
2. If the issue is in the list but grey, select it to make it active.
3. If it isn't in the list, scroll to the bottom, select **+ Create** and type the name in the new blue box. The trash icon next
   to it removes it again.
4. Select **Apply**.

> **Don't select an issue or group that is already blue.** That probably switches it off (not tested).

### Step 3: Add the missing groups

Do this once for each issue:

1. On the issue's row, open the three-dot menu and select **Configure groups**. The *Configure `<Issue>` groups* window opens.
2. If the group is in the list but grey, select it. Pega lists some groups that aren't in use yet.
3. If it isn't in the list, scroll down, select **+ Create** and type the name. Repeat for each missing group.
4. Select **Apply**.

### Step 4: Add descriptions (optional)

On the row's three-dot menu, select **Edit issue** or **Edit group**. For a group you can fill in a **Short description**, a
**Full description**, and the names used for its actions (required, normally `Action` and `Actions`). Then select **Submit**.

### Step 5: Save and check

1. Check that the new issues and groups are listed, and that none has disappeared. Select **Save** once and wait until the
   button changes back to **Edit**. To drop your changes, select **Cancel** instead.
2. Go to **Content → Actions**, start a new action, and check that the issue and group can be picked. Then cancel.
3. **Optional rule check:** these are the rules IREA has for its group Acquire / SME_CrossSell:

| Rule | Example |
|---|---|
| Two classes | `<App>-SR-Acquire-SME_CrossSell` and `CDH-<App>-Acquire-SME_CrossSell` |
| Decision data, which will hold the group's actions | `SME_CrossSell` in class `<App>-SR-Acquire-SME_CrossSell` |
| Engagement policy filters | `NBA_Acquire_SME_CrossSell_E_Customer`, `_A_Customer`, `_S_Customer`, and the same for `_Account` |

In IREA the filters were created more than an hour after the decision data, so they may not be there straight after this save.

---

## Create a customer journey

A customer journey is a named, ordered set of stages, for example Awareness → Consideration → Decision. You create the
journey first, then attach actions to its stages.

### Before you start

- **Access:** you need a login that can open the Customer Decision Hub portal and edit Next-Best-Action Designer. This guide
  was tested with a CDH Administrator access group.
- **Environment:** use a development environment, and check that the portal header shows the right application.
- **Where it saves:** the Taxonomy header shows the ruleset and version, such as `<YourApp>-Artifacts: 01-01-01`. In our
  test the journey was saved straight to that ruleset, **not** to the development branch attached to the application. If
  your team needs changes to go through a branch or a change request, agree the process before you save.
- **Other editors:** Save rewrites the whole journey list, so make sure nobody else is editing Taxonomy.

Decide these values first:

| Value | Guidance | Example |
|---|---|---|
| Journey name | Required. Pega generates the identifier from it, removing spaces and symbols | `Travel Insurance Cross-Sell` → `TravelInsuranceCrossSell` |
| Description | Optional, but useful to others | `Cross-sell travel cover to existing customers` |
| Issue / Group | The part of the business structure the journey belongs to. The Instellars MLP uses **All issues / All groups** for every journey | `All issues / All groups` |
| Availability | Always, Never, or Within a defined time period | `Always` |
| Stages | In order, with the final stage last | `Awareness`, `Consideration`, `Decision` |

### Step 1: Open the Customer journeys screen

1. Open the **Customer Decision Hub** portal in a new tab, see [Open the Customer Decision Hub portal](#open-the-customer-decision-hub-portal).
2. In the left menu, select **Next-Best-Action → Designer**.
3. Select the **Taxonomy** card.
4. Select the **Customer journeys** tab.
5. Select **Edit**. An *Editing* label appears on the Taxonomy card.

### Step 2: Add the journey

1. Select **+ Add customer journey**.
2. Enter the **Name**, and a **Description** if you want one.
3. Under **Issue / Group**, pick the issue, then the group.
4. Choose the **Availability**.
5. Select **Submit**.

Submit only adds the journey to your unsaved edit. Nothing is stored until you select **Save** in step 4.

### Step 3: Set up the stages

Expand the Issue / Group heading and scroll to your journey. New journeys are added at the bottom of the list while you are
editing. Pega starts each one with a blank stage and an end stage called **Complete**.

For Awareness → Consideration → Decision:

1. Type `Awareness` in the blank stage and press **Tab**.
2. Select **+ Add stage** on the journey's row. The new stage appears before the end stage.
3. Type `Consideration` and press **Tab**.
4. On the **Complete** stage, open the three-dot menu and select **Edit stage name**. Replace the text with `Decision` and
   press **Tab**.

> **Rename the Complete stage; don't delete it.** It is the journey's end stage. After renaming, Pega shows "Decision" on
> screen but still stores the stage as `Complete`. This is expected.

Repeat steps 2 and 3 for each extra stage.

### Step 4: Review and save

1. Check the spelling, the stage order, and that no other journey has changed.
2. Scroll up and select **Save**. This can take up to a minute, so don't select it again or close the page.
3. The save is finished when the **Save** button changes back to **Edit**.

To drop your changes instead, select **Cancel** before saving.

### Step 5: Check the result

- **Taxonomy → Customer journeys:** the journey is listed with the right stages, in the right order.
- **Engagement policy → Business structure → `<Issue>` → `<Group>`:** the journey is listed there too, with its status.
- **Optional rule check:** open the decision data rule `JourneyStages` (class `Data-Decision-Request-Customer`). It should
  have one new row per stage, and every row that was there before:

| Field | First stage | Middle stage | End stage |
|---|---|---|---|
| `JourneyLabel` | TestJourney1 | TestJourney1 | TestJourney1 |
| `pyJourney` | TestJourney1 | TestJourney1 | TestJourney1 |
| `StageIndex` | 1 | 2 | 3 |
| `StageLabel` | Awareness | Consideration | Decision |
| `pyStage` | Awareness | Consideration | **Complete** |
| `StageType` | *(not set)* | *(not set)* | **END** |
| `pyIsPropositionActive` | Always | Always | Always |

Saving also updates the timestamps on every journey and may fill blank weight settings on existing ones with defaults
(0 for weights and duration, 1 for interval). We saw this in our test.

### Step 6: Attach actions to the stages

A new journey has no actions. The action must exist first, so create it if you need to.

**Create the action**

Check the **branch** on this form. It can start with a branch selected: change it to **[No branch]**, or the one you agreed on.

1. Go to **Content → Actions**, then select **Create → Action**.
2. Enter the **Label**, then pick the **Issue** and **Group**. These are set when the action is created, so choose carefully.
3. Under **Context**, choose where to save. The form may preselect a development branch. To save straight to the application,
   pick **[No branch]**, then check the ruleset and version.
4. Select **Create and open**. Fill in **Description** and **Benefits**, check **Availability**, then select **Save**.

**Add a web treatment**

1. On the action, open the **Treatments** tab and select **Check out**.
2. Select **Add channel → Inbound → Web**. Hover over *Inbound* to open its submenu; clicking it closes the menu.
3. Select **+ Create**, enter the treatment **Name**, check the **Availability**, then select **Create**. To reuse an existing
   treatment, skip this.
4. Search for the treatment, select **Add**, then **Apply**.
5. Select **Save**, then **Check in**, and enter a comment. Until you check in, only you can see the change.

For mobile, push, SMS and the rest, see [Add treatments for other channels](#add-treatments-for-other-channels).

**Add the action to a stage**

1. In Next-Best-Action Designer, select the **Engagement policy** card.
2. Under **Business structure**, expand the issue and group, then select your journey. Check the name in the page heading.
3. Select **Edit**. On the stage's three-dot menu, select **Add/remove actions**.
4. Select **Add** next to the action, then **Apply**. The action appears under its stage.
5. Select **Save**, and wait for the button to change back to **Edit**.

**Check the result**

| Decision data rule (class `Data-Decision-Request-Customer`) | What it should gain |
|---|---|
| `WebTreatments` | One row for the new treatment |
| `OfferTreatmentsJoin` | One row linking the action and treatment, with channel `Web` |
| `JourneyActions` | One row linking the action, journey and stage |

> **An action set to Always can be offered to customers straight away.** In our test, a new action with no eligibility rules
> was ranked first or second for all three customers we tried. Use **Never** until you are ready, or
> [set its rules](#set-eligibility-applicability-and-suitability-rules) first.

---

## Add treatments for other channels

A **treatment** is what the customer sees in one channel. The journey steps above cover web. Use this section for mobile, push, SMS,
WhatsApp, email and call center. Do the work in two parts: create the treatment, then add it to its action.

> **Mobile is tested; the rest is not.** In December 2026 we created one mobile treatment from the action itself on Infinity 25.1, with
> the steps in *Mobile: create it from the action*. For the other channels we opened the forms and closed them without creating
> anything, so do one treatment per channel first and check it.

### Before you start

- **The channel must be active.** See [Check and create channels](#check-and-create-channels).
- **Every form starts with Availability set to Always.** Change it to **Never** until the content and rules are approved.
- Creating a treatment doesn't send anything. Sending push, SMS, email or WhatsApp messages also needs channel settings,
  such as accounts and a provider, from your CDH administrator. That isn't covered here.
- Have the final text ready. Don't use the action's name as a customer message.

### Step 1: Create the treatment

Go to **Content → Treatments** and open the **Create** menu. Hover over *Inbound* or *Outbound* to open its submenu.

| Channel | Create menu | You must fill in |
|---|---|---|
| Mobile | Inbound → Mobile | Name |
| Call center | Inbound → Inbound Call Center | Name |
| Push | Outbound → Push | Name, **Push message** |
| WhatsApp | Outbound → WhatsApp | Name, **Template type** `DB`, and the template `WhatsAppTemplate` |
| SMS | Outbound → SMS → Internal | Description, issue, group, then the message |
| Email | Outbound → Email → Internal | Description, issue, group, then the subject and body |

**Mobile: create it from the action.** This does steps 1 and 2 in one go:

1. On the action, open the **Treatments** tab and select **Check out**.
2. Select **Add channel → Inbound → Mobile**, then **+ Create**.
3. Enter the **Name**, set **Availability** to **Never**, and create it. In IREA the other fields are optional: description, content
   address, format, click-through link, placement and language. There is no field for a headline, message or button.
4. Search for the new treatment, select **Add**, then **Apply**. Then save and check in the action.

**Mobile, call center, push and WhatsApp** use one form:

1. Enter the **Name** and set **Availability** to **Never**.
2. Fill in the required content. Image address, click-through link, placement and language are optional where the form has them.
3. For WhatsApp, scroll to **Content** and set **Template type** to **DB**. Select the gear icon next to *DB template*, select
   **Add** next to `WhatsAppTemplate`, then **Apply**. If it isn't listed, see
   [The WhatsApp database template](#the-whatsapp-database-template).
4. Select **Create**. To drop the form, select the **X** instead.

**SMS and email** are separate records, so they take more steps:

1. Enter a short description. Pega makes the identifier from it. Pick the same **Issue** and **Group** as the action.
2. Under **Context**, check the branch, ruleset and version.
3. Select **Create and open**. To drop it, select **Cancel** instead.
4. On the **Content** tab, enter the SMS message, or the email subject and body. The SMS editor counts down the remaining
   characters, and the limit appears to be 160. Paste as plain text: several IREA messages contain hidden formatting copied
   from a slide.
5. On the **Details** tab, set **Availability** to **Never**. Then select **Save**, and **Check in** if the button is shown.

### The WhatsApp database template

WhatsApp treatments in Instellars use the **database template** `WhatsAppTemplate`. It doesn't send anything itself. For each
customer who gets the action, Pega writes one row to a database table, and a separate job sends it.

> **The customer sees the action's Benefits text as the message.** Write it for the customer, and fill it in on the action. The
> template has no text of its own.

**Check whether it exists.** Go to **Content → Treatments** and open the **Database** tab. If it isn't visible, use the arrow at the
right end of the tabs. If `WhatsAppTemplate` is listed, use it and don't change it: all WhatsApp treatments share it.

**If it is missing,** create it once. **Don't create the database table yourself.** According to Pega support, Pega creates it from the
template's fields, with extra columns of its own, and a table made by hand can make the template fail. This happens when the
template is first used, not necessarily when you save it. Pega's database user needs permission to create tables.

1. Select **Create → Database** and enter `WhatsAppTemplate` as the description. Leave Issue and Group empty, as in IREA.
2. Check the branch and ruleset under **Context**, then select **Create and open**.
3. On the **Definition** tab, set the database, the table and the writing option **Append to existing data**. IREA uses database
   `ExternalMKTData`, which is part of the standard CDH installation, and table `WHATSAPPOUT`. If a table with that name already
   exists, use a new name. Leave *Finalize template after Action initiation* unticked.
4. On the **Fields** tab, add the fields below. Pega names the table's columns after them. Keep the spelling `IWssue` and `WGrroup`, because
   the job that sends the messages in IREA may look for those names.
5. On the **Finalize** tab, leave the schedule off, as in IREA. Then select **Save**, and **Check in** if the button is shown.

| Field | Value |
|---|---|
| `WCustomerId` | `.Customer.CustomerID` |
| `WPhoneNo` | `.Customer.PrimaryMobilePhone` |
| `IWssue` | `.OfferData.pyIssue` |
| `WGrroup` | `.OfferData.pyGroup` |
| `WOfferName` | `.OfferData.pyName` |
| `WMessage` | `.OfferData.Benefits` (the message) |
| `WProcessed` | Text `"N"` |
| `WStatus` | Text, empty |
| `WInteractionId` | `.OfferData.pxInteractionID` |
| `WMessageId` | Text, empty |

In IREA, the background job `WhatsAppNotification` is meant to send the rows. The job and the WhatsApp connection behind it
aren't part of this guide. The CDH administrator must set them up before any message can go out.

### Step 2: Add it to the action

1. On the action, open the **Treatments** tab and select **Check out**.
2. Select **Add channel**, then the same channel as in step 1.
3. Search for the treatment, select **Add**, then **Apply**.
4. Repeat for the action's other channels, then select **Save** and **Check in**.

### Step 3: Check the result

Each channel has two decision data rules in class `Data-Decision-Request-Customer`. Both should gain one row:

| Channel | Treatments | Links to actions |
|---|---|---|
| Mobile | `MobileTreatments` | `MobileTreatmentsJoin` |
| Push | `PushTreatments` | `PushTreatmentsJoin` |
| SMS | `SMSTreatments` | `SMSTreatmentsJoin` |
| Email | `EmailTreatments` | `EmailTreatmentsJoin` |
| WhatsApp | `OtherTreatments` | `OtherTreatmentsJoin` |
| Call center | `AssistTreatments` | `AssistTreatmentsJoin` |

An SMS message is stored in its own rule of type `Rule-Obj-Corr-SMS`, in class `CDH-<App>-<Issue>-<Group>`.

### Channel treatment eligibility

Each channel's tab under **Content → Treatments** has a **Channel treatment eligibility** box. A rule set there applies to every
treatment in that channel that has **Apply** ticked. In IREA only push has one, `HasOptInPushNotification`, which checks that the
customer agreed to push messages. Changing it affects existing treatments too, so agree it with the other teams first.

---

## Add missing customer and account fields

A rule can only use a field that exists on the customer or on their accounts. Pega calls a field a **property**. Use this section
when a field you need isn't there.

> **Not tested by Instellars.** These steps follow two Pega Academy exercises,
> [for Infinity '26](https://academy.pega.com/challenge/adding-new-property-existing-entity/v7) and
> [for '25](https://academy.pega.com/challenge/use-case-adding-new-property-existing-entity/v5). Add one field first and check it.

### Before you start

- **You need developer access.** Fields are added in Dev Studio (called Infinity Studio in '26), not in the CDH portal. If you
  don't have it, give your administrator the list of fields.
- **Look for the field first, including inherited ones.** Many fields, such as Age and Credit score, come with Pega's
  *1:1 Financial Services Data Model* component. If most of those are missing, ask your administrator to add the component
  instead of creating them one by one.
- **Look for the same thing under another name.** If the customer record already has it, use that field in the rule.
- **Get the type right.** It can't normally be changed after the first save. Use Decimal or Integer for anything compared with a
  number, Date or DateTime for dates, and TrueFalse for yes or no.
- **Create it in your own customer or account class,** for example `<Org>-<App>-Data-Customer`. Never change Pega's classes.

### Step 1: Add the field and its column

1. In Dev Studio, open **Data types** (*Data Objects* in '26) and select **Customer**, or **Account** for an account field.
2. Open the **Records** tab. Under *Source*, open **Actions** and select **Edit Columns**.
3. Add a row with the field's name and type, then select **Submit**. This creates the database column and the Pega property.

If *Edit Columns* isn't offered, the table is managed elsewhere. The administrator then adds the column, and the property is created
with **Create → Data Model → Property** in the customer class.

### Step 2: Map the column

1. From the customer data type, open the **class record** and then its **External Mapping** tab.
2. Add a row: the column name in lower case, and the property name with a dot in front, for example `kycstatus` and `.KYCStatus`.
3. Save. On the **General** tab, select **Test connection** and check that there are no errors.

Change only your own rows. Every customer is read through this record, so a mistake here affects the whole application.

### Step 3: Make it available in rules

1. Go to **Configure → Application → Inventory → Relevant Records** and select the customer or account class.
2. If the field isn't in the table, select **Add records** and add it.
3. On the field's row, open the three-dot menu and select **Associate to categories**. Add **Applicability**, **Eligibility** and
   **Suitability**, then select **OK**. Don't select *Mark as inactive* in the same menu, and don't remove categories that are already there.
4. **Log off and sign in again:** open your initials at the top right and select **Log off**. The field list may not change until you
   sign in again. Reloading the page, or closing and reopening the tab, isn't enough.
5. **Check that the categories were stored:** in Dev Studio, open **Associate to categories** on the field again. The dialog can show the
   categories and still not store them, with no error message. If they are gone, add them again, select **OK**, and sign in again.
6. In the CDH portal, open an action's **Engagement policy** tab, start a condition and check that the field is in the list. Cancel.

> **The category decides where the field shows.** A field with only *Applicability* can be picked in applicability rules, but not in the
> other two. In IREA (2026-12-17), `AppInstalled` was an active relevant record without any category, so no rule could use it.
> The first time the three categories were added, the dialog showed them but they weren't stored. After the next sign-in they were gone.
> On 2026-12-20 they were added again, and after a new sign-in they were still there and the field could be picked in eligibility and
> suitability rules. Each rule type has its own list, so check the one you need.

### Step 4: Check that it has data

A new field is **empty for every customer** until your data feed, or the channel that calls Pega, fills it.

| Field type | While it has no data | What the rule does |
|---|---|---|
| TrueFalse | Counts as **false** | *is true* removes everyone. ***is false* lets everyone through** |
| Number, text or date | Blank | Usually removes everyone, but don't rely on it |

> **Important:** rules such as *Is fraud case open is false* or *NPA flag is false* protect customers. With an empty field they pass
> for everyone, including the people they should stop. Keep the action set to **Never** until the field has real data.

---

## Create a When rule

A **When rule** is a named condition that is either true or false, such as *Is in arrears is true*. You need one for rules that count
accounts, for example *Accounts includes = 0 instances where `IsInArrears` is true*, and for conditions the normal rule screen can't make,
such as a date plus 5 days.

> **Partly tested.** We created one account When rule, *Is in arrears is true*, in Infinity 25.1 in December 2026. It was saved exactly like
> the existing one. **Not tested:** lists of values, several conditions, date expressions, and picking this new rule in an engagement rule. Picking
> existing When rules there did work.

### Before you start

- **You need developer access** to Dev Studio (called Infinity Studio in '26).
- **The fields must exist first.** See [Add missing customer and account fields](#add-missing-customer-and-account-fields).
- **Look for an existing one,** and compare its conditions, not just its name. Never change one that is already there: other rules may use it.
- **Choose the right class.** A condition about one account goes in the account class, `<Org>-<App>-Data-Accounts`. A condition about the
  customer goes in the customer class, `<Org>-<App>-Data-Customer`.

### Step 1: Create it

1. In Dev Studio, select **Create → Decision → When**.
2. Enter the label, and check that the identifier is exactly the name you need.
3. Check **Save to Branch**. The form may start with a branch already chosen. Pick **[No branch]**, or the branch you agreed on. Changing it
   can also change the ruleset and version, so do this first.
4. In **Apply to**, type the class. Check **Add to ruleset** and the version, then select **Create and open**.

### Step 2: Add the conditions

1. On the **Conditions** tab, open the field list, select **Fields** and scroll to the field. Each one shows its data type.
2. Pick the comparison. A true/false field offers only *is true* and *is false*. For several values, use *is in list*.
3. Add a row for each further condition with **+**. The list at the top right joins them all: **Group ANDs** or **Group ORs**. Choose *Use
   advanced logic* to mix the two.
4. Select **Save**. The first save takes effect straight away, with no check-in. To change the rule later, check it out first.

> **The field isn't in the list?** The list shows only some of the fields, even standard ones: about 20 of more than 60 in our account class.
> Make it available as in step 3 of *Add missing customer and account fields*: a **relevant record** with the right categories. Then sign in again, and check that the categories are still there.

For a date calculation, use the **Advanced** tab instead. Pega warns that this limits later editing on the Conditions tab. Choose *expression evaluates to true* and enter the expression. IREA uses this one
to mean "today is at least 5 days after the expected salary date":

```text
@DateTime.CurrentDateTime()>=.NextExpectedSalaryDate+5
```

A When rule in the **account** class can also read customer fields, as `Customer.` plus the field name. First add the page `Customer`, with your
customer class, on the **Pages & Classes** tab. IREA does this in `AccountsCondition7`. We read that rule, but didn't build one ourselves.

### Step 3: Check it

1. Open the rule again and compare the class, conditions and **and** / **or** with your plan.
2. In the CDH portal, open an action's **Engagement policy** tab, start a condition and check that you can pick the rule. For an account
   condition, choose the accounts first, then the count, then the rule. Cancel.
3. If it isn't in the list, add it as a **relevant record** of its class, as in step 3 of *Add missing customer and account fields*.

> **Another way:** when you add an account condition in the portal, the list of When rules also offers **[Create new condition]**. We saw
> this option but didn't use it. With it, you may not need Dev Studio for account conditions. Pega probably chooses the name, such as
> `AccountsCondition_2`. Note the name, and check the saved conditions in the same way.

---

## Add a date period

A date condition compares a field with a period, such as *is before Last 30 days*. Pega comes with 7, 30, 60, 90 and 120 days, *Today*, *Yesterday*,
*Tomorrow*, and weeks, months, quarters and years. Other numbers of days must be added first. IREA has added ten: Last 1, 2, 3, 5, 14 and 21 days, and Next 1, 2, 3 and 5 days.

> **Not tested.** We read how these were made in IREA, on Infinity 25.1, but didn't create one ourselves. Create one first and check it.

1. In Dev Studio, search for the **Field Value** rule `pySymbolicDatePeriod Last 7 days`, or `Next 7 days` for a coming period. Its class is `Embed-SymbolicDatePeriod`.
2. Select **Save as**. Change only the number in the field value, for example `Last 14 days`. Keep the same words and spacing.
3. Save it in your application's ruleset, not in a Pega ruleset.
4. Set the label and the text shown to the user (localized value) to the same words. In IREA, a label still says *Last 7 days* on a rule for *Next 5 days*.
5. Open a date condition and check that the new period is in the list. Then test the condition with one customer inside and one outside the period.

**Read the direction with care.** *Is before Last 30 days* means more than 30 days ago. *Is after Last 30 days* means in the last 30 days. *Is before Next 5 days* means
earlier than 5 days from now, and that includes the past. For "in the next 5 days", use two conditions: *is after Yesterday* and *is before Next 5 days*. Several rules in IREA have
these the wrong way round, so that they never apply.

---

## Set eligibility, applicability and suitability rules

These rules decide which customers an action can be offered to. Together with the contact policy, they make up the action's
**engagement policy**.

| Rule | Question it answers | Insurance example |
|---|---|---|
| **Eligibility** | Does the customer qualify for this action? | The customer must be at least 18 |
| **Applicability** | Is the action relevant to them right now? | Leave out customers who already have this cover |
| **Suitability** | Is it appropriate, and in their interest? | Don't offer extra cover to someone behind on premiums |

The **contact policy** is separate. It limits how often an action is shown, and isn't covered here.

### Choose where to set the rule

| Level | Applies to | Where |
|---|---|---|
| **Action** | One action | The action's **Engagement policy** tab |
| **Group** | Every action in the group, or only its customer or product actions | Next-Best-Action Designer → **Engagement policy** |

Each action also inherits its group's rules by default. Put shared rules on the group, and only the exceptions on the action.

Before you start, write each rule as field, comparison and value, for example "Age, at least, 18".
If the field doesn't exist, see [Add missing customer and account fields](#add-missing-customer-and-account-fields).
For conditions on accounts, see [Create a When rule](#create-a-when-rule).
For date periods that aren't in the list, see [Add a date period](#add-a-date-period).
Then check that your customers have values for it:

1. Go to **Data → Profile Data Sources** and open **Customer**.
2. Open the **Records** tab and find the field's column.

> **Check this first.** In our test, Age was blank for every customer, so the rule `Age is equal to 30` removed the action for
> all of them. Not every column can be used in a rule either: Customer ID was not in the rule's field list.

### Update one action

1. Go to **Content → Actions** and open the action.
2. Open the **Engagement policy** tab, then select **Check out**. The **+** buttons appear only after you check out.
3. Next to **Eligibility**, **Applicability** or **Suitability**, select **+**. All three work the same way.
4. Look at **Inherited from `<Group>`**. It shows the group's rules. Keep **Apply** selected to use them as well as your own.
5. Fill in the condition from left to right:
   1. **Context:** what the rule looks at, such as `Customer`.
   2. **Field:** open the list, select **Fields**, then pick one. Each field shows its data type. Type in the search box
      to filter the list. If a field isn't there, make it available first: a **relevant record** with
      the category of the rule you are building (step 3 of *Add missing customer and account fields*).
   3. **Comparison:** starts as `is equal to`. Pick the one you need, and check it before you save.
      *For Claude:* this is a plain drop-down list. Arrow keys and typing the name didn't work. Select the list, then press the key
      **i** once per step and wait for the form to refresh. For numbers the order was: equal, not equal, less, greater, less or equal, greater or equal.
   4. **Value:** the value to compare with. Select the gear icon next to it for more choices:

      | To compare with | Choose |
      |---|---|
      | Another field, such as *Debt-to-Income Limit* | Type **Another field**, then pick the field |
      | A period, such as *Last 60 days* | Type **Time period** (date fields only) |
      | A list, with *is in list* or *is not in list* | Type **Custom list**, then **Add values**. Don't type quotes: Pega adds them |

      True/false fields have no value: choose *is true* or *is false*.
6. To add another condition, select **+** at the end of the row. Conditions are joined with **and**. The list at the top right
   changes that for all rows: **Group ANDs**, **Group ORs** or **Use advanced logic**. To remove a condition, select its trash icon.
   - **To mix and / or,** choose **Use advanced logic**. The rows get the labels E1, E2 and so on. Type the logic in **Logic string**, for
     example `(E1 AND (E2 OR E3) AND E4)`. The labels follow the order of the rows, so add the rows in the order of your plan.
7. Repeat for the other rule types.
8. Select **Save**, then **Check in**, and enter a comment. Until you check in, only you can see the change.

To drop your changes, select **Discard** instead of checking in.

**To change the value of an existing condition:** check out the action, select the old value, type the new one and press Tab. Select
**Save**. The conditions may disappear from the screen: open the **Details** tab, then **Engagement policy** again, and check
that the new value is there. Then **Check in**. Tested by changing a number from 7 to 14: no other action's rules changed.

The section's three-dot menu also has **Save to library** and **Clear all criteria**, which removes every condition in that
section.

#### Add a condition on accounts

Use this for rules that count accounts, such as *no account may be in arrears*. The When rule must exist first, see
[Create a When rule](#create-a-when-rule).

1. Open the field list, select **Fields**, and select the **+** icon next to **Accounts**. The **>** icon opens its fields instead.
2. As the comparison, choose **instances include**.
3. Select the blue **>= 1** link. Choose the comparison and number you need, such as *is equal to* 0, then select **OK**.
4. In **Select or create condition…**, pick the When rule. The list shows labels, and some are almost the same: IREA has
   *Accounts condition 4*, *Accounts_Condition_4* and *Accounts4*. Check the name after saving.

> **Check the count every time.** It starts at **>= 1**. For *no account in arrears* it must be **= 0**. With >= 1 you get the opposite.

#### What we tested

**Building rules from the catalog.** In December 2026 we built two catalog rules on an unused action, saved them, checked them in, and
compared them with the original IREA rules. Then we removed them.

| Rule | What it covers | Result |
|---|---|---|
| Eligibility of `SalaryCreditSetup` | Accounts with >= 1, *is empty*, *is before* Last 60 days, *is not in list*, and / or logic | Same conditions and logic |
| Suitability of `FestiveRateOffer` | Accounts with = 0, *is less than* another field, *is false*, *is in list* | Same conditions and logic |

- The rules of the other actions in the group didn't change.
- Right after check-in, the **Engagement policy** tab showed no conditions, although they were saved. Wait a moment or open the action again.
- Pega may add a pair of brackets around the logic. That changes nothing.

**Effect on customers.** We saved and checked in one Eligibility rule, `Age is equal to 30`, then removed it:

| Step | Customers offered the action |
|---|---|
| No rules | 8 of 8 |
| Rule checked in | 0 of 8, because Age was blank for all of them |
| Rule cleared and saved, but not checked in | 0 of 8 |
| Cleared rule checked in | 8 of 8 |

Changes took effect at check-in, with no other publishing step, and no other offers were lost.

> **Not tested:** whether the right customers pass and fail these rules, because the test action was never available to anyone. Also
> not tested: checked-in Applicability rules, though that section has the same screen.

### Update a whole group

1. In Next-Best-Action Designer, select the **Engagement policy** card.
2. Under **Business structure**, expand the issue and select the group.
3. Expand **All actions**, **Customer actions** or **Product actions**. Each has its own rules, and the customer and product
   rows show how many actions they cover.
4. **Not tested:** select **Edit**, add the conditions, then select **Save**.

Group rules affect every action they cover, so check that list before you save.

### Check the result

1. Reopen the action and confirm the conditions are correct.
2. Test with at least two customers: one who meets the rules and one who doesn't. Only the first should be offered the action.
   Try values on the boundary too, such as a customer aged exactly 18.
3. Optionally, look at the generated proposition filter rules. There is one per group for each rule type and context, with a
   row for each action that has an entry:

| Rule type | Filter rule name | Example |
|---|---|---|
| Eligibility | `NBA_<Issue>_<Group>_E_<Context>` | `NBA_Nurture_DigitalAdoption_E_Customer` |
| Applicability | `NBA_<Issue>_<Group>_A_<Context>` | `NBA_Nurture_DigitalAdoption_A_Customer` |
| Suitability | `NBA_<Issue>_<Group>_S_<Context>` | `NBA_Nurture_DigitalAdoption_S_Customer` |

Pega generates these rules and several actions share each one, so change them through the screens above, not directly.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| The portal doesn't open from the studio | The popup is blocked. Open the portal's address in a new tab instead, see [Open the Customer Decision Hub portal](#open-the-customer-decision-hub-portal) |
| The conditions of an action disappear after **Save** or **Check in** | Open another tab of the action, then **Engagement policy** again. They are still there |
| No **Edit** button, or journeys are read-only | Check your access. Also check the When rule `AreJourneysEnabledInOpsManager`: when it is true, journeys can only be edited in the **Operations Manager** portal |
| The new journey isn't visible after **Submit** | Expand the Issue / Group heading and scroll to the bottom of the list |
| The end stage is stored as `Complete` | Expected. `StageLabel` holds the name shown on screen |
| The journey is active but has no effect | It has no actions yet. See step 6 |
| There is no **+** next to Eligibility, Applicability or Suitability | Check out the action first |
| The action is offered to nobody | Check its availability and treatment, then its own rules and the rules inherited from its group. Also check that the fields in the rule have values: in our test, a blank field failed the condition |
| The action is offered to everyone | Check that the change was checked in, and that the action or its group has conditions |
| Save keeps spinning | Wait at least a minute. If it still hasn't finished, open the portal again in another tab and check whether the journey was saved before you retry |

---

## For AI assistants

- **Use the portal steps above to create or change journeys.** The Infinity Authoring plugin 0.2.4 has no guidance for
  customer journeys, and `Rule-Decision-DecisionParameters` is not among its supported rule types. Do not use its
  `create-rule` or `update-rule` tools on `JourneyStages`, `JourneyActions`, `ChannelSettings` or the `...Treatments` and `...TreatmentsJoin` rules: each one holds
  entries for the whole application.
- **The plugin can read the rules.** Find `JourneyStages` with `search`, then use `get-rule` with `detail="full"` before and
  after the change. Compare the rows to confirm that only the intended ones were added.
- **Let the user sign in.** Never ask for or enter their password.
- **Open the portal yourself, in a new tab.** Once the user has signed in, go to the address in
  [Open the Customer Decision Hub portal](#open-the-customer-decision-hub-portal), in the same browser. Never use **Launch Portal** or **Preview App**: you
  can't control the popup.
- **Use the portal for engagement rules too.** Change them on the action or group page, not in the generated
  `NBA_..._E_`, `_A_` and `_S_` filter rules, which hold entries for several actions.
- **Get a clear yes before selecting Save.** Show the journey name, Issue / Group, availability, stages, and the ruleset shown
  on screen. Say if it won't go into a branch.
- **Report what you checked** and anything else that the save changed.

To use this file as a Claude skill, copy it to `.claude/skills/pega-cdh-mlp-instellars/SKILL.md` in your project.

## Request template

Copy this, fill it in, and give it to your CDH administrator or AI assistant:

```text
Create a customer journey in Pega CDH.
Application and version: <app name> <version>
Journey name: <name>
Description: <optional>
Issue / Group: <All issues / All groups, or a specific one>
Availability: <Always | Never | dates>
Stages, in order: <stage 1>, <stage 2>, <end stage>
Actions per stage: <optional; they must already exist>
```
