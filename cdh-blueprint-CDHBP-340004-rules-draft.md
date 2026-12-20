# Draft engagement rules for Blueprint CDHBP-340004, based on IREA

> **DEMO VALUES.** Every value in **bold** is an example for a demo, chosen by Claude. None of them comes from the Blueprint or has been approved by a bank.
> Replace them before using these rules for real customers.

**This is a draft for review. Nothing has been created in Pega.** The Blueprint has no engagement rules. These were suggested by Claude from the
Blueprint's descriptions and stages, using the fields and conditions of IREA's own rules.

| Status | Actions | Meaning |
|---|---|---|
| Ready to review | 19 | No value to choose |
| Demo value | 18 | Uses one or more demo values |
| Needs a When rule | 23 | Uses a new When rule from the list below. Most also use demo values |
| Can't be built yet | 4 | A field is missing. Without it the action would go to the wrong customers |

Conditions in a cell are joined with **and**, unless it says **or**.

> **Missed payment: use suitability.** In IREA, `MissedPaymentInLast90Days` can only be picked for suitability (seen in live Pega on 2026-12-20). Where a table below has
> it under applicability, move that whole condition to suitability and join it with **and**, or first add the category *Applicability* to its relevant record. The same
> customers pass. *Early Support Check-In* was built this way in the demo rehearsal.

## Demo values

**1. Limits and values in the rules**

| Condition with the demo value | Value in IREA | Used by |
|---|---|---|
| MonthlyAvgBalance is greater than **50000** | 100000 (MarketOpportunityAlert) | 8 actions |
| MonthlyAvgBalance is greater than **20000** | 100000 (MarketOpportunityAlert) | 1 action |
| MonthlyAvgBalance is greater than **80000** | 100000 (MarketOpportunityAlert) | 8 actions |
| (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | no income limit (SalaryCreditSetup) | 8 actions |
| DaysSinceLastHealthCheck is at least **180** | 180 (BusinessHealthCheckIn) | 1 action |
| DigitalTransactionsPerMonth is at least **10** | 1 (BillPayAutoDebit) | 9 actions |
| CreditScore is at least **750** | 750 (PersonalLoanOffer) | 1 action |
| ApplicationType is in list **"Home Loan","Personal Loan"** | "Home Loan" (MortgageRateLockReminder) | 1 action |
| ApplicationType is equal to **"Credit Card"** | "Home Loan" (MortgageRateLockReminder) | 2 actions |
| ApplicationType is equal to **"Premium Account"** | "Home Loan" (MortgageRateLockReminder) | 2 actions |
| ApplicationCompletionPct is at least **50** | 50 (HighValueApplicationCallbackTask) | 2 actions |
| MinutesSinceLastActivity is at least **30** | 30 (ApplicationDropOffSMSNudge) | 1 action |
| RewardRedemptionRate is less than **20** | 20 (CorporateCardRewardNudge) | 1 action |
| CardActivationDate is after Last **30** days | before Last 21 days, on the dispatch date (CardActivationReminder) | 2 actions |

Amounts have no currency in IREA. They were chosen to fit the incomes and balances of its sample customers.

**2. Values the customer data must hold**

| Field | Demo value | Why |
|---|---|---|
| `CardMinIncome` | **500000** | The lowest income for a card. Compared with `AnnualIncome` |
| `DebttoIncomeLimit` | **36** | The highest debt to income ratio. IREA's loan actions use the same number |

**3. New When rules (account class)**

| When rule | Definition with demo values |
|---|---|
| `IsRewardsCard` | Product type is "Credit Card" and account description is **"Rewards Card"** |
| `IsFlexiCard` | Product type is "Credit Card" and account description is **"Flexi Card"** |
| `IsCashbackCard` | Product type is "Credit Card" and account description is **"Cashback Card"** |
| `IsPremiumCard` | Product type is "Credit Card" and account description is in list **"Gold Card","Platinum Card"** |
| `IsPremiumAccount` | Account description is **"Premium Account"** and account is active |
| `IsNewPremiumAccount` | As `IsPremiumAccount`, and `AccountOpenDate` is after Last **30** days |
| `IsNewInvestment` | Product type is **"Investment"** and `AccountOpenDate` is after Last **30** days |

The four card rules work like IREA's `Accounts_Condition_4`. `AccountOpenDate` and `HasActivePaymentPlan` are standard CDH account fields (found in live Pega on
2026-12-20), but they are not in the field list of the IREA catalog.

**4. New fields,** for the 4 actions that can't be built yet:

- Needs to know that a repayment plan was chosen but not confirmed yet. `HasActivePaymentPlan` only shows plans that are already active. Suggested new field: `RepaymentPlanSelected` (TrueFalse): Instant Plan Confirmation, Consent and Date Capture.
- Needs to know that the customer completed the investment suitability check. IREA has no field for it. Suggested new field: `InvestmentProfileComplete` (TrueFalse): Recommended Plan Ready, Auto-Contribution Prompt.

## Rules for every action

IREA has one rule for the whole application: `IsCustomerActive` is true, `Age` is at least 18, and `IsDeceased` is false. It covers all these actions, so it isn't
repeated below. In a new application it must be created once, at the top level, with its own approval.

**Push:** IREA also checks `HasOptInPushNotification` on the whole push channel. It isn't repeated on each action.

**Left out on purpose**

- The group rule of IREA's credit cards, `IsProspect` is true. These Blueprint actions are for existing customers.
- IREA rules with known mistakes, such as the app login that should be *within* the last 30 days.
- `CreditScore` above 700 for opening an investment account. A credit score doesn't show whether investing suits someone.
- **Anything from the personas about gender, age group, marital status or children.**

**Repayment help** never leaves out customers who are financially vulnerable or in arrears. They are the ones who need it.

## Draft rules

### Goal-Based Investing

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Goal Savings Nudge | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value |  |
| Idle Cash Check-In | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value |  |
| Education Goal Match | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | SavingsGoalSet is true; MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value | No field says which goal the customer chose. Don't use children or age to guess it |
| Retirement Goal Starter | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | SavingsGoalSet is true; MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value | No field says which goal the customer chose. Don't use children or age to guess it |
| Compare Risk Options | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value | The stage trigger ("Customer viewed options") has no field. The rule works without it, but doesn't check that the customer took that step |
| Outcome Projection View | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value | The stage trigger ("Customer viewed options") has no field. The rule works without it, but doesn't check that the customer took that step |
| Recommended Plan Ready | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | – | IsFinanciallyVulnerable is false; BereavementMarker is false | **Can't be built yet** | Needs to know that the customer completed the investment suitability check. IREA has no field for it. Suggested new field: `InvestmentProfileComplete` (TrueFalse) |
| Auto-Contribution Prompt | NumDepositAccount is at least 1; NumInvestmentAccount is equal to 0 | – | IsFinanciallyVulnerable is false; BereavementMarker is false | **Can't be built yet** | Needs to know that the customer completed the investment suitability check. IREA has no field for it. Suggested new field: `InvestmentProfileComplete` (TrueFalse) |
| Welcome To Investing | NumInvestmentAccount is at least 1 | At least 1 account where `IsNewInvestment` is true | BereavementMarker is false | Needs a When rule |  |
| Next Goal Expansion | NumInvestmentAccount is at least 1 | – | IsFinanciallyVulnerable is false; BereavementMarker is false | Ready to review |  |

### Everyday Spend Upgrade

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Rewards Fit Preview | IsCardEligible is true; No account where `IsRewardsCard` is true | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule |  |
| Installment Fit Intro | IsCardEligible is true; No account where `IsFlexiCard` is true; AnnualIncome is at least CardMinIncome | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule |  |
| Rewards Card Recommendation | IsCardEligible is true; No account where `IsRewardsCard` is true; AnnualIncome is at least CardMinIncome | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule | The stage trigger ("Customer opened offer") has no field. The rule works without it, but doesn't check that the customer took that step |
| Premium Upgrade Suggestion | At least 1 account where ProductType is in list "Credit Card"; IsCardEligible is true; No account where `IsPremiumCard` is true; AnnualIncome is at least CardMinIncome | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule | The stage trigger ("Customer opened offer") has no field. The rule works without it, but doesn't check that the customer took that step |
| Fee And Value Clarity | IsCardEligible is true; No account where `IsRewardsCard` is true; AnnualIncome is at least CardMinIncome | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule | The stage trigger ("Customer viewed benefits") has no field. The rule works without it, but doesn't check that the customer took that step |
| PreFilled Eligibility Check | IsCardEligible is true; No account where `IsRewardsCard` is true; AnnualIncome is at least CardMinIncome | ActiveApplicationStatus is empty | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule | The stage trigger ("Customer viewed benefits") has no field. The rule works without it, but doesn't check that the customer took that step |
| Finish Fast Application | IsApplicationInProgress is true; ApplicationType is equal to **"Credit Card"** | ApplicationCompletionPct is less than 100; MinutesSinceLastActivity is at least **30** | IsFinanciallyVulnerable is false; ComplianceHoldFlag is false | Demo value |  |
| Status Confidence Nudge | IsApplicationInProgress is true; ApplicationType is equal to **"Credit Card"** | ApplicationCompletionPct is at least **50**; ApplicationCompletionPct is less than 100 | IsFinanciallyVulnerable is false; ComplianceHoldFlag is false | Demo value |  |
| Welcome To Rewards | At least 1 account where ProductType is in list "Credit Card"; CardActivationDate is not empty | CardActivationDate is after Last **30** days | No account where AccountsCondition_4 is true (card lost or being replaced) | Demo value |  |
| First Spend Booster | At least 1 account where ProductType is in list "Credit Card"; CardActivationDate is not empty | CardActivationDate is after Last **30** days; CardPaymentsIn30Days is equal to 0 | No account where AccountsCondition_4 is true (card lost or being replaced) | Demo value |  |

### Repayment Relief Setup

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Early Support Check-In | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true | IsFraudCaseOpen is false | Ready to review |  |
| Missed Payment Explainer | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true | IsFraudCaseOpen is false | Ready to review |  |
| Self-Serve Help Options | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true | IsFraudCaseOpen is false | Ready to review | The stage trigger ("Customer opened reminder") has no field. The rule works without it, but doesn't check that the customer took that step |
| Reminder Pathway Selector | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true | IsFraudCaseOpen is false | Ready to review | The stage trigger ("Customer opened reminder") has no field. The rule works without it, but doesn't check that the customer took that step |
| Repayment Option Comparison | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true **or** At least 1 account where IsInArrears is true | IsFraudCaseOpen is false | Ready to review | The stage trigger ("Customer visited portal") has no field. The rule works without it, but doesn't check that the customer took that step |
| Affordability Guidance Prompt | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true **or** At least 1 account where IsInArrears is true | IsFraudCaseOpen is false | Ready to review | The stage trigger ("Customer visited portal") has no field. The rule works without it, but doesn't check that the customer took that step |
| Instant Plan Confirmation | NumLoanAccount is at least 1 | – | IsFraudCaseOpen is false | **Can't be built yet** | Needs to know that a repayment plan was chosen but not confirmed yet. `HasActivePaymentPlan` only shows plans that are already active. Suggested new field: `RepaymentPlanSelected` (TrueFalse) |
| Consent and Date Capture | NumLoanAccount is at least 1 | – | IsFraudCaseOpen is false | **Can't be built yet** | Needs to know that a repayment plan was chosen but not confirmed yet. `HasActivePaymentPlan` only shows plans that are already active. Suggested new field: `RepaymentPlanSelected` (TrueFalse) |
| Welcome to Your Plan | NumLoanAccount is at least 1 | At least 1 account where HasActivePaymentPlan is true | IsFraudCaseOpen is false | Ready to review | There is no start date for the plan, so it reaches everyone with an active plan. Show it only once |
| Ongoing Reminder Setup | NumLoanAccount is at least 1 | At least 1 account where HasActivePaymentPlan is true | IsFraudCaseOpen is false | Ready to review |  |

### Premium Account Lift

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Eligibility Nudge | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule |  |
| Threshold Benefit Preview | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule |  |
| Convenience Led Invitation | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule | The stage trigger ("Customer opened invitation") has no field. The rule works without it, but doesn't check that the customer took that step |
| Bundled Value Prompt | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule | The stage trigger ("Customer opened invitation") has no field. The rule works without it, but doesn't check that the customer took that step |
| Side By Side Comparison | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule | The stage trigger ("Customer viewed details") has no field. The rule works without it, but doesn't check that the customer took that step |
| Proof Of Fit Reminder | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule | The stage trigger ("Customer viewed details") has no field. The rule works without it, but doesn't check that the customer took that step |
| Fast Track Activation | IsApplicationInProgress is true; ApplicationType is equal to **"Premium Account"**; No account where `IsPremiumAccount` is true | ApplicationCompletionPct is less than 100 | IsFinanciallyVulnerable is false; ComplianceHoldFlag is false | Needs a When rule |  |
| Terms Confidence Prompt | IsApplicationInProgress is true; ApplicationType is equal to **"Premium Account"**; No account where `IsPremiumAccount` is true | ApplicationCompletionPct is at least **50**; ApplicationCompletionPct is less than 100 | IsFinanciallyVulnerable is false; ComplianceHoldFlag is false | Needs a When rule |  |
| Welcome To Premium | At least 1 account where `IsPremiumAccount` is true | At least 1 account where `IsNewPremiumAccount` is true | – | Needs a When rule | If an upgrade keeps the old account, its opening date stays old too. Then a separate upgrade date is needed |
| Next Best Relationship Step | At least 1 account where `IsPremiumAccount` is true | – | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule |  |

### Outside a journey: Grow / Cards

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Rewards Card Upgrade | At least 1 account where ProductType is in list "Credit Card"; IsCardEligible is true; No account where `IsRewardsCard` is true | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule |  |
| Complementary Card Match | IsCardEligible is true; No account where `IsCashbackCard` is true; AnnualIncome is at least CardMinIncome | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule |  |
| Premium Card Path | At least 1 account where ProductType is in list "Credit Card"; IsCardEligible is true; AnnualIncome is at least CardMinIncome; No account where `IsPremiumCard` is true | – | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule |  |

### Outside a journey: Grow / Deposits

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Premium Account Upgrade | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule |  |
| Bundle Savings Journey | NumDepositAccount is at least 1 | MonthlyAvgBalance is greater than **20000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value |  |
| Self-Serve Deposit Hub | NumDepositAccount is at least 1; DigitalBankingEnrolled is true | – | IsFinanciallyVulnerable is false; IsFraudCaseOpen is false | Ready to review |  |

### Outside a journey: Grow / Investments & Wealth

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Goal Journey Upgrade | NumDepositAccount is at least 1; AppInstalled is true | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value |  |
| AI Portfolio Next | NumDepositAccount is at least 1 | MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value |  |
| Wealth Bundle Expansion | NumDepositAccount is at least 1 | MonthlyAvgBalance is greater than **50000** | IsFinanciallyVulnerable is false; BereavementMarker is false | Demo value |  |

### Outside a journey: Grow / Lending — Consumer

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Collections Self-Cure Upgrade | NumLoanAccount is at least 1 | MissedPaymentInLast90Days is true | IsFraudCaseOpen is false | Ready to review | Filed under Grow, but it is about repayment stress. It must not use the sales rules |
| Borrower Experience Bundle | NumLoanAccount is at least 1 | – | IsFraudCaseOpen is false | Ready to review | The text also promises new offers. Consider plainer text, or add the sales suitability rules |
| Underwriting Fast-Track | CreditScore is at least **750**; NPAFlag is false | ActiveApplicationStatus is empty | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; DebtToIncomeRatio is less than DebttoIncomeLimit; RecentDeclineFlag is false | Demo value |  |

### Outside a journey: Service / Cards

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Rewards Self-Serve Setup | At least 1 account where ProductType is in list "Credit Card"; AppInstalled is true | RewardRedemptionRate is less than **20** | IsFraudCaseOpen is false | Demo value |  |
| Card Service Guidance | At least 1 account where ProductType is in list "Credit Card" | – | – | Ready to review | No suitability rule: a customer with a lost card or a fraud case needs this help too |
| Premium Upgrade Nudge | At least 1 account where ProductType is in list "Credit Card"; IsCardEligible is true; AnnualIncome is at least CardMinIncome; No account where `IsPremiumCard` is true | DigitalTransactionsPerMonth is at least **10** | IsFinanciallyVulnerable is false; MissedPaymentInLast90Days is false; No account where IsInArrears is true; RecentDeclineFlag is false | Needs a When rule | Filed under Service, but it sells an upgrade, so it has the sales suitability rules |

### Outside a journey: Service / Deposits

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Premium Upgrade Path | NumDepositAccount is at least 1; No account where `IsPremiumAccount` is true | MonthlyAvgBalance is greater than **80000** **or** (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | IsFinanciallyVulnerable is false; IsInActiveComplaint is false | Needs a When rule | Filed under Service, but it sells an upgrade |
| Self-Serve Account Hub | NumDepositAccount is at least 1; DigitalBankingEnrolled is true | – | IsFraudCaseOpen is false | Ready to review |  |
| Smart Savings Guidance | NumDepositAccount is at least 1 | – | BereavementMarker is false | Ready to review |  |

### Outside a journey: Service / Investments & Wealth

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Goal Journey Checkup | NumInvestmentAccount is at least 1; AppInstalled is true | DaysSinceLastHealthCheck is at least **180** | BereavementMarker is false | Demo value |  |
| Portfolio Insights Hub | NumInvestmentAccount is at least 1 | – | BereavementMarker is false | Ready to review |  |
| Self-Serve Wealth Help | NumInvestmentAccount is at least 1; DigitalBankingEnrolled is true | – | IsFraudCaseOpen is false | Ready to review |  |

### Outside a journey: Service / Lending — Consumer

| Action | Eligibility | Applicability | Suitability | Status | Note |
|---|---|---|---|---|---|
| Collections Self-Serve Assist | NumLoanAccount is at least 1 | – | IsFraudCaseOpen is false | Ready to review |  |
| Borrower Journey Guide | IsApplicationInProgress is true **or** NumLoanAccount is at least 1 | – | IsFraudCaseOpen is false | Ready to review |  |
| Underwriting Document Help | IsApplicationInProgress is true; ApplicationType is in list **"Home Loan","Personal Loan"** | ApplicationCompletionPct is less than 100 | ComplianceHoldFlag is false | Demo value |  |

## Where each condition comes from

| Condition | IREA action | Copied or changed |
|---|---|---|
| NumDepositAccount is at least 1 | FDMaturityReinvestment | Changed: IREA asks for more than 1 |
| NumInvestmentAccount is equal to 0 | OpenANewInvestmentAccount | Same condition |
| NumInvestmentAccount is at least 1 | OpenANewInvestmentAccount | Changed: reversed |
| MonthlyAvgBalance is greater than **50000** | MarketOpportunityAlert | Demo value: IREA has 100000 |
| MonthlyAvgBalance is greater than **20000** | MarketOpportunityAlert | Demo value: IREA has 100000 |
| MonthlyAvgBalance is greater than **80000** | MarketOpportunityAlert | Demo value: IREA has 100000 |
| (SalaryCreditorFlag is true and AnnualIncome is at least **1000000**) | SalaryCreditSetup | Demo value: IREA has no income limit |
| IsFinanciallyVulnerable is false | OpenANewInvestmentAccount | Same condition |
| BereavementMarker is false | SavingsGoalSetup | Same condition |
| SavingsGoalSet is true | SavingsGoalSetup | Changed: reversed |
| DaysSinceLastHealthCheck is at least **180** | BusinessHealthCheckIn | Demo value: IREA has 180 |
| At least 1 account where ProductType is in list "Credit Card" | CardActivationReminder | Same condition |
| IsCardEligible is true | LifestyleCardRecommendation | Same condition |
| No account where `IsRewardsCard` is true | LifestyleCardRecommendation | New When rule: same check, other card name |
| No account where `IsFlexiCard` is true | LifestyleCardRecommendation | New When rule: same check, other card name |
| No account where `IsCashbackCard` is true | LifestyleCardRecommendation | New When rule: same check, other card name |
| No account where `IsPremiumCard` is true | LifestyleCardRecommendation | New When rule: same check, other card name |
| AnnualIncome is at least CardMinIncome | LifestyleCardRecommendation | Same condition |
| DigitalTransactionsPerMonth is at least **10** | BillPayAutoDebit | Demo value: IREA has 1 |
| RecentDeclineFlag is false | HighValueApplicationCallbackTask | Same condition |
| NPAFlag is false | HighValueApplicationCallbackTask | Same condition |
| MissedPaymentInLast90Days is false | PreApprovedLoanOffer | Same condition |
| MissedPaymentInLast90Days is true | PreApprovedLoanOffer | Changed: reversed, because this action is for these customers |
| No account where IsInArrears is true | PreApprovedLoanOffer | Same condition |
| At least 1 account where IsInArrears is true | PreApprovedLoanOffer | Changed: reversed, because this action is for these customers |
| DebtToIncomeRatio is less than DebttoIncomeLimit | PreApprovedLoanOffer | Same condition |
| CreditScore is at least **750** | PersonalLoanOffer | Demo value: IREA has 750 |
| NumLoanAccount is at least 1 | PersonalLoanOffer | Changed: reversed |
| ActiveApplicationStatus is empty | InSessionLoanCalculator | Same condition |
| IsApplicationInProgress is true | ApplicationDropOffSMSNudge | Same condition |
| ApplicationType is in list **"Home Loan","Personal Loan"** | MortgageRateLockReminder | Demo value: IREA has "Home Loan" |
| ApplicationType is equal to **"Credit Card"** | MortgageRateLockReminder | Demo value: IREA has "Home Loan" |
| ApplicationType is equal to **"Premium Account"** | MortgageRateLockReminder | Demo value: IREA has "Home Loan" |
| ApplicationCompletionPct is less than 100 | ApplicationDropOffSMSNudge | Same condition |
| ApplicationCompletionPct is at least **50** | HighValueApplicationCallbackTask | Demo value: IREA has 50 |
| MinutesSinceLastActivity is at least **30** | ApplicationDropOffSMSNudge | Demo value: IREA has 30 |
| ComplianceHoldFlag is false | ApplicationDropOffSMSNudge | Same condition |
| IsFraudCaseOpen is false | WinBackAfterInactivity | Same condition |
| IsInActiveComplaint is false | ChurnRiskIntervention | Same condition |
| AppInstalled is true | FirstQRPaymentIncentive | Same condition |
| DigitalBankingEnrolled is true | BulkPaymentUploadNudge | Same condition |
| RewardRedemptionRate is less than **20** | CorporateCardRewardNudge | Demo value: IREA has 20 |
| CardActivationDate is not empty | CardActivationReminder | Changed: reversed |
| CardActivationDate is after Last **30** days | CardActivationReminder | Demo value: IREA has before Last 21 days, on the dispatch date |
| No account where AccountsCondition_4 is true (card lost or being replaced) | CardActivationReminder | Same condition |
| CardPaymentsIn30Days is equal to 0 | – | New: the field is in IREA, but no IREA rule uses it |
| No account where `IsPremiumAccount` is true | – | New When rule: new When rule |
| At least 1 account where `IsPremiumAccount` is true | – | New When rule: new When rule |
| At least 1 account where `IsNewPremiumAccount` is true | – | New When rule: new When rule |
| At least 1 account where `IsNewInvestment` is true | – | New When rule: new When rule |
| At least 1 account where HasActivePaymentPlan is true | – | New: standard CDH account field; no IREA rule uses it |
## Tried on paper with IREA's 70 sample customers

This was a calculation with the sample files of 2026-12-17, **not a test in Pega**. The files leave several fields empty, so the number of deposit, loan and investment accounts
and the balance were worked out from the account list. Empty true/false fields counted as false, and the two values under *Values the customer data must hold* were filled in.

| Result | Actions |
|---|---|
| Customers who pass | 42: Collections Self-Cure Upgrade (3); Borrower Experience Bundle (4); Collections Self-Serve Assist (4); Borrower Journey Guide (4); Goal Journey Upgrade (54); AI Portfolio Next (7); Wealth Bundle Expansion (7); Rewards Card Upgrade (3); Complementary Card Match (13); Premium Card Path (2); Card Service Guidance (12); Premium Upgrade Nudge (2); Premium Account Upgrade (12); Bundle Savings Journey (62); Premium Upgrade Path (12); Smart Savings Guidance (70); Goal Savings Nudge (7); Idle Cash Check-In (7); Education Goal Match (2); Retirement Goal Starter (2); Compare Risk Options (7); Outcome Projection View (7); Rewards Fit Preview (13); Installment Fit Intro (13); Rewards Card Recommendation (13); Premium Upgrade Suggestion (2); Fee And Value Clarity (13); PreFilled Eligibility Check (9); Early Support Check-In (3); Missed Payment Explainer (3); Self-Serve Help Options (3); Reminder Pathway Selector (3); Repayment Option Comparison (3); Affordability Guidance Prompt (3); Welcome to Your Plan (1); Ongoing Reminder Setup (1); Eligibility Nudge (12); Threshold Benefit Preview (12); Convenience Led Invitation (12); Bundled Value Prompt (12); Side By Side Comparison (12); Proof Of Fit Reminder (12) |
| Nobody passes, because no sample customer is in that situation | 7: Portfolio Insights Hub; Welcome To Investing; Next Goal Expansion; Welcome To Rewards; First Spend Booster; Welcome To Premium; Next Best Relationship Step |
| Can't be worked out, because the field is empty for everyone | 11: Underwriting Fast-Track; Underwriting Document Help; Goal Journey Checkup; Self-Serve Wealth Help; Rewards Self-Serve Setup; Self-Serve Deposit Hub; Self-Serve Account Hub; Finish Fast Application; Status Confidence Nudge; Fast Track Activation; Terms Confidence Prompt |

**As the sample data is now, most of these rules won't work in Pega.** These customer fields are empty for all 70 customers: `NumDepositAccount`, `NumInvestmentAccount`, `NumLoanAccount`, `MonthlyAvgBalance`, `CreditScore`, `BereavementMarker`, `NPAFlag`, `RecentDeclineFlag`, `ComplianceHoldFlag`, `RewardRedemptionRate`, `DaysSinceLastHealthCheck`, `DigitalBankingEnrolled`, `IsApplicationInProgress`, `ApplicationType`, `ApplicationCompletionPct`, `MinutesSinceLastActivity`. `CardMinIncome` and
`DebttoIncomeLimit` are not in the import file at all.


## Before these rules are created

- Check that each field exists in the customer's application and **has values**. An empty true/false field counts as false, so *is false* lets everyone through.
- **Replace every demo value** with one the bank has approved.
- Have the bank's compliance team review the investment, lending and repayment rules.
- Test each rule with a customer who should get the offer, one who shouldn't, and one exactly on the limit.
