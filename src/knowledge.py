# Knowledge guides: written in our own words from the official sources listed with each guide.
# Re-check figures against the sources whenever rules change, and update CHECKED.

CHECKED = "8 Dec 2026"

GROUPS = [
    ("buy", "Buying an HDB flat"),
    ("sell", "Selling an HDB flat"),
    ("private", "Buying private property and ECs"),
    ("money", "Loans and legal fees"),
    ("own", "Owning a home"),
    ("life", "Life events"),
    ("launch", "New launches"),
]

HDB = "https://www.hdb.gov.sg"
SRC = {
    "fp_jv": ("EdgeProp: Valley Point and Fraser Suites Singapore to be redeveloped into luxury mixed-use riverfront project", "https://www.edgeprop.sg/property-news/valley-point-and-fraser-suites-singapore-be-redeveloped-luxury-mixed-use-riverfront-project"),
    "fp_fht": ("Frasers Property: proposed optimisation of the Frasers Hospitality Trust portfolio", "https://www.frasersproperty.com/press-releases/2026/frasers-property-proposes-fht-portfolio-optimisation"),
    "ura_tx": ("URA: private residential transactions (caveats lodged)", "https://www.ura.gov.sg/property-market-information/pmiResidentialTransactionSearch"),
    "overview": ("HDB: Overview of the resale flat buying process", HDB + "/buying-a-flat/resale-flats/process-for-buying-a-resale-flat/overview"),
    "eip": ("HDB: Ethnic Integration Policy and SPR quota", HDB + "/buying-a-flat/resale-flats/process-for-buying-a-resale-flat/resale-flat-planning/eip-and-spr-quota"),
    "financing": ("HDB: Mode of financing for a resale flat", HDB + "/buying-a-flat/resale-flats/process-for-buying-a-resale-flat/resale-flat-planning/mode-of-financing"),
    "rfv": ("HDB: Request for Value", HDB + "/buying-a-flat/resale-flats/process-for-buying-a-resale-flat/option-to-purchase/request-for-value"),
    "buy_approval": ("HDB: Approval of resale application (buyers), fees and initial payment", HDB + "/buying-a-flat/resale-flats/process-for-buying-a-resale-flat/resale-flat-application/approval-of-application"),
    "buy_completion": ("HDB: Resale flat completion for buyers", HDB + "/buying-a-flat/resale-flats/process-for-buying-a-resale-flat/resale-flat-completion"),
    "sell_manage": ("HDB: Managing the sale of your flat", HDB + "/managing-my-home/selling-a-flat/process-for-selling-a-flat/resale-flat-planning/managing-the-sale-of-flat"),
    "sell_approval": ("HDB: Approval of resale application (sellers), fees", HDB + "/managing-my-home/selling-a-flat/process-for-selling-a-flat/resale-flat-application/approval-of-application"),
    "sell_completion": ("HDB: Resale flat completion for sellers", HDB + "/managing-my-home/selling-a-flat/process-for-selling-a-flat/resale-flat-completion"),
    "extension": ("HDB: Temporary extension of stay", HDB + "/managing-my-home/selling-a-flat/process-for-selling-a-flat/resale-flat-application/request-for-temporary-extension-of-stay"),
    "hdb_loan": ("HDB: Housing loan from HDB", HDB + "/buying-a-flat/flat-grant-and-loan-eligibility/housing-loan/housing-loan-from-hdb"),
    "fi_loan": ("HDB: Housing loan from financial institutions", HDB + "/buying-a-flat/flat-grant-and-loan-eligibility/housing-loan/housing-loan-from-financial-institutions"),
    "life": ("HDB: Retain flat following life events", HDB + "/managing-my-home/home-ownership/change-of-flat-owners-or-occupiers/retain-flat-following-life-events"),
    "mas_ltv": ("MAS: Loan tenure and loan-to-value limits", "https://www.mas.gov.sg/regulation/explainers/new-housing-loans/loan-tenure-and-loan-to-value-limits"),
    "mas_tdsr": ("MAS: MSR and TDSR rules", "https://www.mas.gov.sg/regulation/explainers/new-housing-loans/msr-and-tdsr-rules"),
    "moneysense": ("MoneySense: How home loans work", "https://www.moneysense.gov.sg/how-home-loans-work/"),
    "abs": ("Association of Banks in Singapore: Home loans guide", "https://www.abs.org.sg/docs/library/home-loan-(english)-(updated-august-2026).pdf"),
    "iras_sd": ("IRAS: Stamp duty rates", "https://www.iras.gov.sg/quick-links/tax-rates/stamp-duty"),
    "iras_pt": ("IRAS: Property tax rates", "https://www.iras.gov.sg/taxes/property-tax/property-owners/property-tax-rates"),
    "mof_pt": ("MOF: Property tax rebate for owner-occupied homes in 2027", "https://www.mof.gov.sg/news-resources/newsroom/government-will-grant-one-off-property-tax-rebate-for-all-owner-occupied-residential-properties-in-2027/"),
    "mof_scc": ("MOF: S&CC and U-Save rebates, October 2026", "https://www.mof.gov.sg/news-resources/newsroom/more-than-1-million-singaporean-hdb-households-to-receive--s-cc-and-double-u-save-rebates-in-october-2026/"),
    "hps": ("CPF Board: Home Protection Scheme", "https://www.cpf.gov.sg/member/infohub/educational-resources/protect-your-home-insurance-for-your-hdb-flat"),
    "cpf_sd": ("CPF Board: Property fees you can pay with CPF, including stamp duty", "https://www.cpf.gov.sg/service/article/which-property-related-fees-can-i-use-my-cpf-savings-for"),
    "cpf_fees": ("CPF Board: HDB option fee and housing expenses", "https://www.cpf.gov.sg/member/infohub/educational-resources/hdb-option-fee-and-housing-expenses-you-should-know"),
    "mylegacy": ("MyLegacy: What happens to a jointly owned property", "https://ask.gov.sg/mylegacy/questions/clof41iut007n5v0xjysbo3qe"),
    "iras_rates": ('IRAS: Stamp duty rates (BSD, ABSD, SSD)', 'https://www.iras.gov.sg/quick-links/tax-rates/stamp-duty'),
    "iras_absd": ("IRAS: Additional Buyer's Stamp Duty (ABSD)", "https://www.iras.gov.sg/taxes/stamp-duty/for-property/buying-or-acquiring-property/additional-buyer's-stamp-duty-(absd)"),
    "iras_ssd": ("IRAS: Seller's Stamp Duty (SSD) for residential property", 'https://www.iras.gov.sg/taxes/stamp-duty/for-property/selling-or-disposing-property/seller%27s-stamp-duty-(ssd)-for-residential-property'),
    "iras_couple": ('IRAS: Remission of ABSD for a married couple', 'https://www.iras.gov.sg/taxes/stamp-duty/for-property/appeals-refunds-reliefs-and-remissions/common-stamp-duty-remissions-and-reliefs-for-property/remission-of-absd-for-a-married-couple'),
    "iras_seniors": ('IRAS: ABSD concession for single Singapore Citizen seniors', 'https://www.iras.gov.sg/taxes/stamp-duty/for-property/appeals-refunds-reliefs-and-remissions/common-stamp-duty-remissions-and-reliefs-for-property/absd-concession-for-single-singapore-citizen-(sc)-seniors'),
    "mas_ssd25": ('MAS, MOF and MND: Higher SSD rates and 4-year holding period, 3 July 2025', 'https://www.mas.gov.sg/news/media-releases/2025/extension-of-the-holding-period-of-sellers-stamp-duty-and-higher-ssd-rates'),
    "mnd_absd": ('MND: ABSD revisions to support seniors and the built environment sector', 'https://www.mnd.gov.sg/newsroom/speeches/view/absd-revisions-to-support-seniors-and-the-built-environment-sector'),
    "mas_ltv": ('MAS: Loan tenure and loan-to-value limits', 'https://www.mas.gov.sg/regulation/explainers/new-housing-loans/loan-tenure-and-loan-to-value-limits'),
    "mas_macro": ('MAS: Macroprudential policies in Singapore (LTV, TDSR, tenure)', 'https://www.mas.gov.sg/publications/macroprudential-policies-in-singapore'),
    "mas_floor": ('MAS: Reply on the 4% medium-term interest rate floor, October 2022', 'https://www.mas.gov.sg/news/parliamentary-replies/2022/reply-to-parliamentary-question-on-setting-total-debt-servicing-ratio-medium-term-interest-rate-floor-at-4-per-cent-per-annum'),
    "moneysense": ('MoneySense: Buying a property, how much can you afford?', 'https://www.moneysense.gov.sg/buying-a-property-how-much-can-you-afford/'),
    "hdb_ec_elig": ('HDB: Eligibility to buy an Executive Condominium', 'https://www.hdb.gov.sg/cs/infoweb/residential/buying-a-flat/executive-condominium/eligibility'),
    "hdb_ec_after": ('HDB: Conditions after buying an Executive Condominium', 'https://www.hdb.gov.sg/residential/buying-a-flat/executive-condominium/conditions-after-buying-for-ec'),
    "gov_ndr26": ('gov.sg: National Day Rally 2026, higher income ceiling for new ECs', 'https://www.gov.sg/ndr2026/families/'),
    "hdb_ec_sites": ('HDB: Upcoming EC developments and tender dates', 'https://www.hdb.gov.sg/-/media/buying-a-flat/executive-condominiums/finding-an-ec/Upcoming-EC-development.pdf'),
    "edgeprop_ec26": ('EdgeProp: 10-year MOP and no Deferred Payment Scheme for new EC sites, 8 May 2026', 'https://www.edgeprop.sg/property-news/government-tightens-ec-rules-10-year-mop-deferred-payment-scheme-removal-and-higher-first-timer'),
    "dbs_ec": ('DBS: Is an executive condo worth buying? (2026 rule changes)', 'https://www.dbs.com.sg/personal/articles/nav/my-home/is-an-executive-condo-worth-buying'),
    "ura_buy": ('URA: Buying property, including uncompleted homes', 'https://www.ura.gov.sg/guidelines/property-and-business-owners/property/buying-property/'),
    "ura_otp": ('URA: Standard Option to Purchase, delivery and exercise periods', 'https://www.ura.gov.sg/Corporate/Guidelines/Circulars/coh08-02'),
    "ura_reissue": ('URA: Restriction on re-issuing an Option to Purchase', 'https://www.ura.gov.sg/guidelines/archived-circulars/coh20-03/'),
    "ura_hdr26": ('URA: Strengthening the Housing Developers Rules, from 31 Dec 2026', 'https://www.ura.gov.sg/guidelines/circulars/coh26-03/'),
    "ura_stages": ('URA: Stages of completion in the standard Sale and Purchase Agreement', 'https://www.ura.gov.sg/guidelines/archived-circulars/coh97-01/'),
    "pg_pps": ('PropertyGuru: Condo progressive payment schedule, all stages', 'https://www.propertyguru.com.sg/property-guides/condo-payment-schedule-97560'),
}

GUIDES = [
# ---------------------------------------------------------------- buying
{"slug": "checks-before-option-fee", "group": "buy", "icon": "check",
 "title": "Checks to make before you pay the option fee",
 "short": "Checks before paying the option fee",
 "summary": "Once the seller grants you the Option to Purchase, money changes hands and the clock starts. Make these checks first, so you don't lose your option fee or end up with a flat you can't finance.",
 "body": """
<h2>1. Your HDB Flat Eligibility (HFE) letter is valid</h2>
<p>If you're taking an HDB loan, the seller can only grant you the OTP when you already hold a valid HFE letter. You need it again when you submit your part of the resale application. An HFE letter lasts 9 months, so check the expiry date against your likely timeline.</p>
<p>If you're taking a bank loan, get an In-Principle Approval early. You must have a valid Letter of Offer from the bank before you exercise the OTP.</p>

<h2>2. The ethnic and SPR quotas allow you to buy</h2>
<p>Every HDB block and neighbourhood has limits for each ethnic group under the Ethnic Integration Policy (EIP). Households where all buyers are non-Malaysian PRs also need to fit within the SPR quota: 8% for the block and 5% for the neighbourhood.</p>
<ul>
<li>You can buy if you're of the same ethnic group and household citizenship as the seller, or if your group is still within the limits after you buy.</li>
<li>HDB updates the quotas on the 1st of every month. The figures that count are the ones for the month your complete resale application reaches HDB.</li>
<li>Check the quota three times: when the OTP is granted, when you exercise it, and when you submit the resale application. You can check on the HDB Flat Portal, where it's also shown on each resale listing.</li>
</ul>

<h2>3. The seller is allowed to sell</h2>
<ul>
<li>The seller must have registered an Intent to Sell at least 7 days before granting you the OTP.</li>
<li>The seller must have met their minimum occupation period (MOP). They can show this on their MyHDB page.</li>
</ul>

<h2>4. The remaining lease works for you</h2>
<p>How much CPF you can use, and how much HDB will lend, depends on whether the remaining lease covers the youngest buyer up to age 95. If it doesn't, both are cut proportionally and you pay more in cash. Check the lease on HDB Map and run CPF Board's housing usage calculator before you commit.</p>

<h2>5. You have the cash for the early payments</h2>
<p>The option fee, the option exercise fee and the $120 Request for Value fee must be paid in cash. If you're taking a bank loan, at least 5% of the price must also be in cash. See <a href="what-it-costs-to-buy-an-hdb-flat.html">what it costs to buy an HDB flat</a> for the full list.</p>

<h2>6. The flat itself</h2>
<ul>
<li><b>Renovations.</b> After the application is accepted, HDB inspects the flat for unauthorised works. The seller has to fix anything found, but it can delay completion. Ask about any hacked walls or structural changes.</li>
<li><b>Upgrading.</b> Ask whether any upgrading programme is billed or coming, and who will pay.</li>
<li><b>Items left behind.</b> Agree on the furniture and fittings staying in the flat, and list them in the OTP's inventory.</li>
<li><b>Moving dates.</b> If the seller wants to stay on after completion, agree on it now. See <a href="vacant-possession-and-key-handover.html">vacant possession and key handover</a>.</li>
</ul>
""",
 "sources": ["overview", "eip", "financing", "sell_manage", "sell_approval"]},

{"slug": "why-follow-the-hdb-resale-process", "group": "buy", "icon": "steps",
 "title": "The HDB resale process, step by step, and why it matters",
 "short": "The HDB resale process",
 "summary": "An HDB resale runs on fixed steps and deadlines set by HDB. Miss one and you can lose your deposit, your loan, or the flat. Here's the order, and what goes wrong when people skip ahead.",
 "body": """
<h2>The steps</h2>
<ol class="kb-steps">
<li><b>Get your HFE letter</b> (and a bank In-Principle Approval if you're taking a bank loan).</li>
<li><b>Find a flat and agree on the price.</b> The seller must have had an Intent to Sell registered for at least 7 days.</li>
<li><b>Seller grants the Option to Purchase (OTP).</b> You pay the option fee of $1 to $1,000. The option period is 21 calendar days, ending at 4pm on the last day.</li>
<li><b>Submit a Request for Value by the next working day</b> if you're using CPF or a loan. The result usually comes within 10 working days.</li>
<li><b>Convert the bank's In-Principle Approval into a Letter of Offer</b>, if you're taking a bank loan.</li>
<li><b>Exercise the OTP</b> within the option period, after the valuation result is out. You pay the option exercise fee. Together with the option fee, it's capped at $5,000.</li>
<li><b>Both sides submit the resale application</b> within the timeframe agreed in the OTP.</li>
<li><b>HDB accepts the application</b> within 28 working days of receiving everything.</li>
<li><b>Endorse the documents and pay the fees.</b> The documents are ready about 3 weeks after acceptance.</li>
<li><b>HDB approves</b>, about 2 weeks after endorsement and payment.</li>
<li><b>Completion</b>, about 8 weeks after acceptance. Keys change hands.</li>
</ol>

<h2>Why the order matters</h2>
<ul>
<li><b>No valid HFE letter, no OTP.</b> If you plan to take an HDB loan, the seller cannot grant the OTP without your valid HFE letter. Getting this wrong voids the basis of the deal.</li>
<li><b>Exercising before the valuation is out isn't allowed.</b> You have to wait for the Request for Value result. That result also sets how much CPF and loan you can use, so it decides how much cash you need.</li>
<li><b>Quotas can change month to month.</b> They're checked again when the full application reaches HDB. Delay can mean a quota that was open is now closed.</li>
<li><b>Deadlines are contractual.</b> The OTP has a fixed timeframe for submitting the application. Changing it needs both parties to agree.</li>
<li><b>Completion can't be brought forward.</b> The date in HDB's acceptance letter is the earliest possible. To defer it, both sides must agree in writing within a week of acceptance.</li>
<li><b>Side deals outside the forms aren't protected.</b> HDB won't mediate private arrangements, such as an extension of stay. Put agreements in writing.</li>
</ul>
<p>Use digital payments for the option and exercise fees, so there's independent proof of what was paid.</p>
""",
 "sources": ["overview", "rfv", "sell_manage", "buy_completion", "buy_approval"]},

{"slug": "how-hdb-values-a-flat", "group": "buy", "icon": "scale",
 "title": "How an HDB flat is valued",
 "short": "How HDB values a flat",
 "summary": "The valuation decides how much CPF and loan you can use. Anything you agree to pay above it, the cash over valuation (COV), must come from cash.",
 "body": """
<h2>When a valuation happens</h2>
<p>If you're paying with CPF or a loan, you submit a Request for Value to HDB by the next working day after the OTP is granted. The fee is $120. If an inspection is needed, an HDB-appointed valuer contacts the seller to arrange a visit. The result usually comes within 10 working days and stays valid for 3 months.</p>
<p>Buyers paying fully in cash, without CPF or a loan, don't need a Request for Value.</p>

<h2>What the value is used for</h2>
<ul>
<li>Loans are based on the <b>lower</b> of the price or the value. An HDB loan is up to 75% of that figure.</li>
<li>CPF use is capped at the lower of the price or the value, and may be pro-rated if the lease doesn't cover the youngest buyer to age 95.</li>
<li>Anything above the value has to be paid in cash.</li>
</ul>

<h2>What valuers generally look at</h2>
<p>HDB doesn't publish its formula. Valuers mainly compare recent sales of similar flats nearby, then adjust for differences. Factors that commonly matter:</p>
<ul>
<li><b>Recent comparable sales</b>: same flat type and size, same or nearby blocks, recent months</li>
<li><b>Floor level</b> and <b>view or facing</b></li>
<li><b>Floor area</b> and <b>flat model</b></li>
<li><b>Remaining lease</b></li>
<li><b>Location</b>: MRT, schools, town centre, amenities</li>
<li><b>Condition of the flat</b>. Expensive renovation usually adds far less to the value than it cost.</li>
</ul>

<h2>How to estimate it yourself</h2>
<p>Look at recent sales in the same block and nearby blocks for the same flat type. <a href="../transactions.html#block-search">Our block search</a> shows HDB's official resale records. This is a guide, not a valuation.</p>
""",
 "sources": ["rfv", "financing", "hdb_loan"]},

{"slug": "what-it-costs-to-buy-an-hdb-flat", "group": "buy", "icon": "receipt",
 "title": "What it costs to buy an HDB resale flat",
 "short": "Cost of buying an HDB flat",
 "summary": "Beyond the price, a resale buyer pays stamp duty, legal and registration fees, and HDB's processing fees. Some must be paid in cash. Here's the full list, with a worked example.",
 "body": """
<h2>Paid early, in cash</h2>
<table class="kb-table"><tr><th>Item</th><th>Amount</th><th>When</th></tr>
<tr><td>Option fee</td><td>$1 to $1,000</td><td>When the OTP is granted</td></tr>
<tr><td>Option exercise fee</td><td>Up to $5,000 together with the option fee</td><td>When you exercise the OTP</td></tr>
<tr><td>Request for Value</td><td>$120</td><td>Next working day after the OTP</td></tr>
<tr><td>Resale application fee</td><td>$80 ($40 for 1- and 2-room)</td><td>When you submit your part of the application</td></tr>
</table>
<p>The option and exercise fees form your deposit, which is part of the price, not an extra cost.</p>

<h2>Paid after HDB accepts the application (cash or CPF)</h2>
<table class="kb-table"><tr><th>Item</th><th>Amount</th></tr>
<tr><td>Buyer's stamp duty</td><td>On the higher of the price or the valuation: 1% on the first $180,000, 2% on the next $180,000, 3% on the next $640,000, then 4%, 5% and 6% on higher bands. PRs buying their first resale flat also pay 5% additional buyer's stamp duty. It can come from CPF. With a private lawyer, you may have to pay it in cash first and claim it back from CPF later. Ask your lawyer about the deadline, as IRAS charges a penalty for late payment.</td></tr>
<tr><td><b>Stamp duty on the mortgage</b> (only if you take a loan)</td><td><b>0.4% of the loan, capped at $500.</b> Any loan of $125,000 or more pays the full $500. No loan, no mortgage stamp duty.</td></tr>
<tr><td>Legal fees</td><td>With HDB as your lawyer: a fee for the purchase, plus a fee for the mortgage if you take an HDB loan. HDB's online Legal Fees Enquiry, linked from HDB's fees page, gives the exact amounts. With a private lawyer (needed for a bank loan): the firm's fee plus GST, often about $1,500 to $3,000, and you still pay HDB a small conveyancing fee of $5 plus GST. See <a href="hdb-lawyer-vs-private-lawyer.html">HDB lawyer vs a private lawyer</a>.</td></tr>
<tr><td>Registration fees to SLA</td><td>Title search $32, transfer $38.30, buyer's caveat $64.45. With an HDB loan, add mortgage registration $38.30 and a mortgagee's caveat $64.45.</td></tr>
<tr><td>Initial payment</td><td>25% of the lower of price or value with an HDB loan or a 75% bank loan. With a bank loan, at least 5% must be cash.</td></tr>
</table>

<h2>At completion</h2>
<ul>
<li>The balance not covered by CPF, grants and the loan, in cash. Private lawyers usually ask for a cashier's order a few working days before completion.</li>
<li>Your share of this year's property tax, repaid to the seller in cash</li>
<li>HDB fire insurance, compulsory with an HDB loan</li>
<li>The first month of service and conservancy charges</li>
<li>If you agreed to the seller staying on for up to 3 months, HDB's $20 admin fee for the extension of stay</li>
</ul>
<h2>After completion: Home Protection Scheme</h2>
<ul>
<li>If you use CPF to pay your monthly instalments on an HDB flat, with an HDB or a bank loan, you must be covered under CPF's <b>Home Protection Scheme (HPS)</b>, unless your own insurance qualifies you for an exemption.</li>
<li>HPS is mortgage-reducing insurance. It pays off the loan if an owner dies, becomes terminally ill or totally and permanently disabled, up to age 65 or until the loan is paid off.</li>
<li>The yearly premium is paid from CPF and depends on your age, loan and share of cover. Owners' cover must add up to at least 100% of the loan. CPF Board's HPS premium calculator gives your figure.</li>
</ul>

<h2>Worked example: $550,000 flat, HDB loan, HDB as lawyer</h2>
<table class="kb-table"><tr><th>Item</th><th>Amount</th></tr>
<tr><td>Buyer's stamp duty</td><td>$11,100</td></tr>
<tr><td>Stamp duty on the $412,500 mortgage (0.4%, capped)</td><td>$500</td></tr>
<tr><td>HDB legal fee for the purchase (incl. GST)</td><td>about $561</td></tr>
<tr><td>HDB legal fee for the mortgage (incl. GST)</td><td>about $639</td></tr>
<tr><td>SLA registration and caveats</td><td>$237.50</td></tr>
<tr><td>HDB miscellaneous fee</td><td>$16.35</td></tr>
<tr><td>Request for Value and application fee</td><td>$200</td></tr>
<tr><td><b>Total fees and duties</b></td><td><b>about $13,250</b></td></tr>
<tr><td>Initial payment (25%), cash or CPF</td><td>$137,500</td></tr>
</table>
<p class="small muted">Assumes the valuation equals the price, a Singapore citizen buyer and a 75% loan. Not included: fire insurance, HPS premiums, and property tax and S&amp;CC from completion. Your own figures depend on your price, loan and lawyer.</p>
<h2>Same flat with a bank loan and a private lawyer</h2>
<table class="kb-table"><tr><th>Item</th><th>Amount</th></tr>
<tr><td>Buyer's stamp duty</td><td>$11,100</td></tr>
<tr><td>Stamp duty on the mortgage</td><td>$500</td></tr>
<tr><td>Private lawyer's fee, plus GST</td><td>about $1,500 to $3,000, set by the firm</td></tr>
<tr><td>Paid to HDB: conveyancing fee, caveats, title search</td><td>about $166 ($5.45 + $128.90 + $32)</td></tr>
<tr><td>Request for Value and application fee</td><td>$200</td></tr>
<tr><td>Cash downpayment (at least 5%)</td><td>$27,500 in cash, with the other 20% from cash or CPF</td></tr>
</table>
<p class="small muted">The bank sometimes subsidises the lawyer's fee and may claw it back if you redeem the loan early. HDB's fire insurance is compulsory only with an HDB loan. With a bank loan, check whether the bank requires its own fire insurance.</p>
""",
 "sources": ["financing", "buy_approval", "buy_completion", "extension", "iras_sd", "cpf_sd", "hps", "cpf_fees"]},

# ---------------------------------------------------------------- selling
{"slug": "what-it-costs-to-sell-an-hdb-flat", "group": "sell", "icon": "cash",
 "title": "What it costs to sell an HDB flat, and the cash you'll get",
 "short": "Cost of selling, cash you get",
 "summary": "Your sale price first repays your loan and the CPF you used, with interest. Fees and any unpaid bills come off next. What's left is your cash.",
 "body": """
<h2>Where the sale money goes, in order</h2>
<ol class="kb-steps">
<li><b>Your outstanding housing loan</b>, to HDB or the bank.</li>
<li><b>The CPF you used</b>, plus the interest it would have earned (accrued interest), back to your CPF Ordinary Account.</li>
<li><b>Fees and dues</b>: legal fees, and anything owed to IRAS, HDB or the town council.</li>
<li><b>The balance is your cash</b>, paid into your bank account by the next working day after completion when HDB acts for you.</li>
</ol>
<p>The CPF refund goes to your CPF account, not to you in cash. HDB arranges it within 7 to 14 working days after completion, or your private lawyer does.</p>

<h2>Seller's fees when HDB is your lawyer</h2>
<ul>
<li><b>Legal fee for the transfer</b>: 6.75 cents per $100 on the first $30,000, 5.40 cents on the next $30,000 and 4.50 cents on the rest, including GST.</li>
<li><b>Discharge of an HDB loan</b>: $47.95 (3-room), $59.95 (4-room), $71.90 (5-room), $83.90 (executive).</li>
<li><b>Title search</b> $32, <b>registration of discharge</b> $38.30 (if the lease has been issued), miscellaneous $5.45.</li>
</ul>
<p>With a private lawyer, you pay their fee instead of HDB's transfer fee. A bank loan may also have a penalty if you sell during its lock-in period. See <a href="fixed-vs-floating-bank-loans.html">fixed vs floating bank loans</a>.</p>

<h2>Bills to settle before completion</h2>
<ul>
<li>Property tax <b>up to the end of the year</b>. The buyer repays their share at completion.</li>
<li>Service and conservancy charges <b>up to the completion date</b>, with a confirmation letter signed by the town council.</li>
<li>Stop any GIRO for the flat: S&amp;CC, property tax, utilities.</li>
</ul>

<h2>Seller's stamp duty</h2>
<p>This applies if you sell within the holding period. For homes bought on or after 4 July 2025, it's 4 years. HDB owners rarely pay it, because the minimum occupation period is longer, but the two are separate rules.</p>

<h2>Worked example: selling for $550,000 with HDB as lawyer</h2>
<table class="kb-table"><tr><th>Item</th><th>Amount</th></tr>
<tr><td>Sale price</td><td>$550,000</td></tr>
<tr><td>Outstanding HDB loan</td><td>− $200,000</td></tr>
<tr><td>CPF refund ($180,000 used + $30,000 accrued interest)</td><td>− $210,000</td></tr>
<tr><td>HDB legal fee, loan discharge and registration (4-room)</td><td>− about $393</td></tr>
<tr><td><b>Cash to you</b></td><td><b>about $139,600</b></td></tr>
</table>
<p class="small muted">The deposit you received from the buyer counts as part of the price. Your CPF statement shows the exact amount used and the accrued interest. Our <a href="../sell.html#proceeds-calc">cash from selling calculator</a> works it out for your figures.</p>
""",
 "sources": ["sell_manage", "sell_approval", "sell_completion", "fi_loan", "iras_sd"]},

{"slug": "vacant-possession-and-key-handover", "group": "sell", "icon": "key",
 "title": "Vacant possession and key handover: what to expect",
 "short": "Vacant possession and keys",
 "summary": "At completion, the buyer becomes the owner and gets the keys. The seller must have moved out by then, unless both sides agreed on a temporary extension of stay.",
 "body": """
<h2>What vacant possession means</h2>
<p>The seller and everyone living with them must have moved out, with their belongings, before the completion appointment. Only items you agreed on in the OTP's inventory list stay behind. Completion happens about 8 weeks after HDB accepts the resale application.</p>

<h2>Before completion</h2>
<ul>
<li><b>Joint inspection.</b> Once the seller has moved out, both sides arrange a visit. Check that the agreed items are there and in working order, that nothing unexpected was removed, and that the flat is empty.</li>
<li><b>Keys.</b> The seller brings the full set to the appointment, including duplicates, gate keys, letterbox keys and access cards.</li>
<li><b>Seller's bills.</b> Property tax paid to the end of the year, and S&amp;CC paid to completion with the town council's confirmation letter.</li>
<li><b>Buyer's insurance.</b> If you're taking an HDB loan, bring a valid HDB fire insurance certificate. It covers the structure and HDB fittings, not your renovation or contents.</li>
</ul>

<h2>At the completion appointment</h2>
<ul>
<li>The seller signs the transfer and hands over the keys. The buyer acknowledges receiving them.</li>
<li>The buyer signs the HDB mortgage, if taking an HDB loan.</li>
<li>Property tax for the year is split between buyer and seller.</li>
<li>With HDB as your lawyer, you attend in person at HDB Hub. With private lawyers, their representative can attend for you.</li>
</ul>

<h2>When the seller needs more time: extension of stay</h2>
<p>A seller who has already committed to buy a <b>completed</b> home in Singapore can ask to stay on for <b>up to 3 months</b> after completion. It ends automatically at 3 months.</p>
<ul>
<li>It's up to the buyer to agree. Settle it before the OTP is granted, and both sides declare it in the resale application.</li>
<li>The seller can't be renting out the whole flat. If the sale is under the Enhanced Contra Facility, the seller must be the contra party.</li>
<li>It's a private arrangement. Both sides may sign an agreement covering any payment to the buyer. HDB won't mediate disputes.</li>
<li><b>Buyer's costs during the extension</b>: loan instalments, S&amp;CC without rebates, property tax at non-owner-occupied rates, and a $20 HDB admin fee.</li>
<li>The buyer's minimum occupation period starts only after the extension ends.</li>
</ul>
<p class="small muted">Tip: buyers often ask for a holding sum or a monthly payment during the extension, and a final inspection when the seller leaves. Put it in writing.</p>
""",
 "sources": ["sell_completion", "buy_completion", "extension", "sell_manage"]},

# ---------------------------------------------------------------- money
{"slug": "hdb-loan-eligibility", "group": "money", "icon": "bank",
 "title": "HDB loan eligibility: who qualifies and how much you can borrow",
 "short": "HDB loan eligibility",
 "summary": "An HDB loan has a fixed, low interest rate and no lock-in, but strict eligibility rules. Your HFE letter tells you whether you qualify and how much you can borrow.",
 "body": """
<h2>Who qualifies</h2>
<ul>
<li>At least one buyer is a <b>Singapore citizen</b>.</li>
<li><b>Household income</b> of no more than $16,000 a month for families, $24,000 for extended families, or $8,000 for singles under the Single Singapore Citizen scheme. These ceilings apply to HFE applications from 24 August 2026.</li>
<li><b>No private home</b>, in Singapore or overseas, owned by anyone in the application, and none sold in the 30 months before applying. Owning up to one non-residential property as a household is allowed.</li>
<li>The core family has <b>not taken two or more HDB loans</b> before.</li>
<li>Singles aged 35 and above can use it for a 5-room or smaller resale flat.</li>
<li>You must be <b>working</b> when you apply for the HFE letter and when the loan is paid out. HDB also looks at your income, job stability, other debts and repayment record.</li>
</ul>

<h2>How much you can borrow</h2>
<ul>
<li><b>Up to 75%</b> of the lower of the price or the valuation. This is lower if the remaining lease doesn't cover the youngest buyer to age 95.</li>
<li><b>Instalment cap</b>: no more than 30% of your gross monthly income. For example, $8,000 a month allows up to $2,400 a month.</li>
<li><b>Loan period</b>: the shortest of 25 years, 65 minus the buyers' average age, or the remaining lease minus 20 years.</li>
<li>HDB works out your amount using at least a 3.0% interest rate, even though you pay the actual rate.</li>
</ul>

<h2>The interest rate</h2>
<p>The concessionary rate is 0.1 percentage point above the CPF Ordinary Account rate, and is reviewed quarterly.</p>

<h2>Rules on your CPF</h2>
<p>You can keep up to $20,000 in each buyer's CPF Ordinary Account. The rest must go into the purchase before the loan is granted.</p>

<h2>Taking a second HDB loan</h2>
<p>You must put in your full CPF refund and part of the cash from selling your last flat. Generally you can keep the higher of $25,000 or 50% of the cash proceeds. If you buy before selling, you pay a commercial rate until you sell within 6 months and pay down the loan.</p>

<h2>Things to know</h2>
<ul>
<li>The HFE letter is valid for 9 months, and the loan amount is fixed at the time you apply.</li>
<li>You can switch from an HDB loan to a bank loan later, but <b>you can never switch from a bank loan back to HDB</b>.</li>
<li>After a loan is paid out, you can't take another HDB loan for 30 months.</li>
</ul>
""",
 "sources": ["hdb_loan", "fi_loan", "financing"]},

{"slug": "fixed-vs-floating-bank-loans", "group": "money", "icon": "chart",
 "title": "Bank home loans: fixed vs floating rates, and the fees to watch",
 "short": "Bank loans: fixed vs floating",
 "summary": "Bank loans can be cheaper than an HDB loan when rates are low, but come with lock-ins, penalties and clawbacks. Know the fees before you sign, and before you sell or refinance.",
 "body": """
<h2>Fixed rate</h2>
<p>The rate stays the same for a set period, often 2 to 3 years, so your instalment is predictable. After that period the loan switches to a floating rate. Fixed packages almost always come with a lock-in.</p>

<h2>Floating rate</h2>
<p>The rate moves with a reference rate, usually SORA (Singapore Overnight Rate Average) plus a spread, or with the bank's own board or deposit-based rate. Your instalment can go up or down. Some floating packages have a lock-in and some don't.</p>

<h2>Fees and clauses to check</h2>
<table class="kb-table"><tr><th>Clause</th><th>What it means</th></tr>
<tr><td>Lock-in period</td><td>Usually at least 2 years. Repaying in full, selling or refinancing during it triggers a penalty.</td></tr>
<tr><td>Prepayment penalty</td><td>Commonly about 1.5% of the amount repaid. On a $400,000 loan, that's about $6,000.</td></tr>
<tr><td>Partial prepayment fee</td><td>Some packages charge for paying down part of the loan early.</td></tr>
<tr><td>Legal subsidy clawback</td><td>If the bank paid part of your legal fees, it may claw this back if you redeem within a set period.</td></tr>
<tr><td>Cancellation fee</td><td>Charged if you cancel the loan after accepting but before it's drawn down.</td></tr>
<tr><td>Conversion or repricing fee</td><td>Charged when switching to another package with the same bank.</td></tr>
</table>

<h2>Bank loan rules for any home (MAS)</h2>
<ul>
<li><b>Loan-to-value</b>: up to 75% for your first housing loan, 45% for a second, 35% for a third. Lower limits apply if the tenure goes past 30 years (25 for HDB) or past age 65.</li>
<li><b>Cash downpayment</b>: at least 5% of the price for a 75% loan.</li>
<li><b>TDSR</b>: all your monthly debts combined can't exceed 55% of your gross income.</li>
<li><b>MSR</b>: for HDB flats, and ECs bought from a developer, the mortgage can't exceed 30% of income.</li>
<li><b>Maximum tenure</b>: 30 years for HDB, 35 years for private homes.</li>
</ul>

<h2>Practical tips</h2>
<ul>
<li>If you might sell within 2 to 3 years, for example soon after MOP, avoid a long lock-in.</li>
<li>Refinancing an owner-occupied home isn't subject to the TDSR or LTV limits. Review your package when the lock-in ends.</li>
<li>An HDB flat with a bank loan can be refinanced only to another bank, never back to HDB.</li>
<li>Ask for the bank's Residential Property Loan Fact Sheet, which lists the fees in one place.</li>
</ul>
""",
 "sources": ["moneysense", "abs", "mas_ltv", "mas_tdsr", "fi_loan"]},

{"slug": "hdb-lawyer-vs-private-lawyer", "group": "money", "icon": "doc",
 "title": "HDB as your lawyer vs a private lawyer: fees and differences",
 "short": "HDB lawyer vs private lawyer",
 "summary": "HDB's conveyancing is usually the cheapest option, but you can only use it if you're not taking a bank loan. Here's how the two compare.",
 "body": """
<h2>Who can use HDB as their lawyer</h2>
<ul>
<li><b>Buyers taking an HDB loan, or no loan.</b> You can choose HDB or a private lawyer.</li>
<li><b>Buyers taking a bank loan.</b> You'll need a private law firm, usually one on the bank's panel, because the bank's mortgage has to be handled by a private firm.</li>
<li><b>Sellers.</b> You can use HDB for the sale. If your flat still has a bank mortgage, the bank's discharge needs a private lawyer.</li>
</ul>

<h2>HDB's fees for buyers</h2>
<p><b>For the purchase</b>: charged on the price, plus GST. 13.50 cents per $100 on the first $30,000, 10.80 cents on the next $30,000, and 9 cents on the rest.</p>
<p><b>For the HDB mortgage</b>: charged on the loan amount. Because HDB acts both for you (the mortgagor) and for itself as the lender (the mortgagee), the mortgage fee works out to about one and a half times the purchase scale.</p>
<p>On a $550,000 flat with a $412,500 HDB loan, that's about $561 for the purchase and $639 for the mortgage, including GST. HDB's online Legal Fees Enquiry gives your exact figures.</p>
<p>With a bank loan, the bank's own lawyers handle the mortgage and charge separately, so check with your bank.</p>
<p>Registration and caveat fees to SLA are payable whichever lawyer you use. See <a href="what-it-costs-to-buy-an-hdb-flat.html">what it costs to buy an HDB flat</a>.</p>

<h2>HDB's fees for sellers</h2>
<p>Charged on the price, including GST: 6.75 cents per $100 on the first $30,000, 5.40 cents on the next $30,000, and 4.50 cents on the rest. That's about $257 on a $550,000 sale, plus loan discharge and registration fees.</p>

<h2>Private lawyers</h2>
<p>Private conveyancing for an HDB purchase with a bank loan typically costs around $2,500 to $3,000, according to CPF Board. Banks sometimes subsidise part of this, which may be clawed back if you redeem the loan early.</p>

<h2>Other differences</h2>
<table class="kb-table"><tr><th></th><th>HDB as lawyer</th><th>Private lawyer</th></tr>
<tr><td>Cost</td><td>Lowest, set by HDB</td><td>Higher, set by the firm</td></tr>
<tr><td>Completion appointment</td><td>You attend in person at HDB Hub</td><td>Their representative can attend for you</td></tr>
<tr><td>With a bank loan</td><td>Not available for buyers</td><td>Required</td></tr>
<tr><td>Fees can be paid by CPF</td><td>Yes</td><td>Yes</td></tr>
</table>
""",
 "sources": ["buy_approval", "sell_approval", "buy_completion", "cpf_fees"]},

# ---------------------------------------------------------------- owning
{"slug": "town-council-and-property-tax", "group": "own", "icon": "home",
 "title": "Town council charges and property tax: what HDB owners pay",
 "short": "S&CC and property tax",
 "summary": "Every HDB owner pays monthly service and conservancy charges (S&CC) to the town council, and yearly property tax to IRAS. Here's how each is worked out.",
 "body": """
<h2>Service and conservancy charges (S&amp;CC)</h2>
<p>S&amp;CC pays for cleaning, lifts, lighting and upkeep of common areas. Each town council sets its own rates by flat type.</p>
<ul>
<li>Singaporean households pay a <b>reduced rate</b>. The <b>normal rate</b> applies, for example, if the flat is vacant, or rented to or owned by a company.</li>
<li>As a rough guide, a 4-room flat pays about $70 a month at the reduced rate and about $80 to $90 at the normal rate, depending on the town council. Check your town council's website for exact rates.</li>
<li>Singaporean households get rebates each year. For FY2026: 3.5 months for 1- and 2-room flats, 2.5 months for 3- and 4-room, 2 months for 5-room, and 1.5 months for executive flats.</li>
</ul>

<h2>Property tax</h2>
<p><b>Property tax = annual value (AV) × tax rate.</b> The AV is IRAS's estimate of the yearly rent your flat could earn. For HDB flats, it's reviewed every year.</p>
<p><b>If you live in the flat (owner-occupier rates from 1 Jan 2025)</b></p>
<table class="kb-table"><tr><th>Annual value</th><th>Rate</th></tr>
<tr><td>First $12,000</td><td>0%</td></tr><tr><td>Next $28,000</td><td>4%</td></tr>
<tr><td>Next $10,000</td><td>6%</td></tr><tr><td>Next $25,000</td><td>10%</td></tr>
<tr><td>Higher bands</td><td>14% rising to 32%</td></tr></table>
<p><b>If you don't live in it</b> (rented out or vacant), non-owner-occupier rates apply: 12% on the first $30,000, rising to 36% above $60,000. Owner-occupier rates apply to only one home.</p>
<p><b>2027 rebate.</b> Owner-occupied HDB flats get 15% off the 2027 bill. Owner-occupied private homes get 10%, capped at $100. 1- and 2-room flats pay no property tax. 2027 bills are due by 31 January 2027.</p>
<p><b>Example.</b> A flat with an AV of $26,400, lived in by the owner: 4% × $14,400 = $576, less the 15% rebate, so about $490 for 2027.</p>

<h2>When you buy or sell</h2>
<ul>
<li>The seller pays the full year's property tax. At completion, the buyer repays the seller for the rest of the year.</li>
<li>The seller pays S&amp;CC up to the completion date. The buyer pays from then on.</li>
<li>If the seller stays on under an extension, the buyer pays S&amp;CC without rebates and property tax at non-owner-occupied rates for that period.</li>
</ul>
""",
 "sources": ["iras_pt", "mof_pt", "mof_scc", "sell_approval", "extension"]},

# ---------------------------------------------------------------- life events
{"slug": "inheriting-an-hdb-flat", "group": "life", "icon": "family",
 "title": "Inheriting an HDB flat: what happens and what to do",
 "short": "Inheriting an HDB flat",
 "summary": "What happens to an HDB flat when an owner dies depends on how it's held. In joint tenancy it passes automatically. Otherwise it follows the will or the law, with deadlines to act.",
 "body": """
<h2>First: how is the flat held?</h2>
<table class="kb-table"><tr><th>How it's held</th><th>What happens</th></tr>
<tr><td><b>Joint tenancy</b>, most married couples</td><td>The share passes automatically to the surviving owner(s), whatever the will says.</td></tr>
<tr><td><b>Sole owner</b> or <b>tenancy-in-common</b></td><td>The owner's share goes by the will, or by the Intestate Succession Act if there's no will. For Muslims, it follows the Syariah Court's inheritance certificate.</td></tr>
</table>

<h2>Joint tenancy: what the surviving owner does</h2>
<ul>
<li>Lodge a <b>Notice of Death</b> with SLA. You can do it yourself, through your own lawyer, or through HDB at the branch managing the flat.</li>
<li>Bring your IC, the original death certificate and the title document, if any. Pay the registration and conveyancing fees.</li>
<li>You can keep the flat if you're a Singapore citizen or PR, at least 21, and meet HDB's eligibility rules.</li>
</ul>

<h2>Sole owner or tenancy-in-common: the steps</h2>
<ol class="kb-steps">
<li><b>Get the court grant.</b> A Grant of Probate if there's a will, or a Grant of Letters of Administration if there isn't. You can apply yourself or through a lawyer.</li>
<li><b>Apply for transmission within 6 months</b> of the grant. This registers the executor or administrator's legal right over the flat. Use your own lawyer or ask HDB to act.</li>
<li><b>Within 12 months of transmission</b>, either:
  <ul><li>transfer the flat to eligible beneficiaries (Singapore citizens or PRs, 21 or older, meeting HDB's rules), or</li>
  <li>sell the flat on the open market.</li></ul></li>
</ol>

<h2>Things to know</h2>
<ul>
<li>Beneficiaries who aren't eligible to own the flat still receive their share of the sale money.</li>
<li>The flat can be sold only if it had met its minimum occupation period as of the date of death.</li>
<li>Studio apartments, 2-room Flexi flats on short lease, Community Care Apartments and Lease Buyback flats can't be sold. They're returned to HDB.</li>
<li>An outstanding bank loan may mean extra fees for the bank's lawyers.</li>
<li>Making a will, and checking how your flat is held, saves your family time and cost.</li>
</ul>
""",
 "sources": ["life", "mylegacy"]},
 {"slug": "the-river-opus-what-we-know", "group": "launch", "icon": "home", "checked": "18 Dec 2026",
  "title": "The River Opus: what we know so far",
  "short": "The River Opus: what we know",
  "summary": "The River Opus is Frasers Property and Mitsubishi Estate's 999-year redevelopment of Valley Point on River Valley Road: about 407 homes, with a preview targeted for end February 2027. Here's what has been announced, and how its sister project sold.",
  "body": """
<h2>What it is</h2>
<p>The River Opus will replace Valley Point (an office and shopping block) and Fraser Suites Singapore at 491, 491A and 491B River Valley Road, in District 10. Frasers Property and Mitsubishi Estate announced the redevelopment on 30 September 2026, as a joint venture that Frasers Property holds 51% of and Mitsubishi Estate 49%.</p>
<p>The plan is for about 407 homes, including sky villas, a new 184-unit Fraser Suites serviced residence, and shops and restaurants facing the Singapore River. Valley Point and Fraser Suites are due to close on 31 March 2027.</p>

{{FIG:Singapore_River_at_River_Valley_facing_west.jpg|River Valley from above, with today's Fraser Suites tower (left), on the site of The River Opus}}

<h2>Why the 999-year lease matters</h2>
<p>Most new condos in Singapore sit on 99-year land. A 999-year lease is close to freehold in practice: the remaining lease won't shrink enough in your lifetime to affect bank loans, CPF use or resale value. That's unusual for a new launch this close to Orchard and the city centre.</p>

<h2>The site</h2>
<ul>
<li>Land area of about 13,439 sq m, zoned commercial and residential.</li>
<li>Maximum gross floor area of about 54,309 sq m, which is a plot ratio of about 4.</li>
<li>Great World MRT (Thomson–East Coast Line) is about 800 m away, with Havelock and Tiong Bahru close by. Great World mall is next door, and the Singapore River promenade is a short walk.</li>
</ul>

<h2>Key dates</h2>
<ul>
<li><b>30 September 2026:</b> joint venture announced.</li>
<li><b>End February 2027 (target):</b> preview. Dates are the developer's targets and can change.</li>
<li><b>31 March 2027:</b> Valley Point and Fraser Suites close.</li>
<li><b>2031 (target):</b> completion.</li>
</ul>

<h2>What it might cost</h2>
<p>Prices aren't out yet.</p>
{{SISTER}}
<p>We'll update our <a href="../new-launches/the-river-opus.html">River Opus page</a> as soon as indicative prices are released.</p>

<h2>How buying at the launch works</h2>
<ol>
<li><b>Preview:</b> visit the showflat and pick the units you like.</li>
<li><b>Ballot:</b> on booking day, buyers are called in the order of a ballot. A good ballot number means your first choice is likely still available.</li>
<li><b>Booking:</b> you pay a 5% booking fee for the Option to Purchase. You then have about 3 weeks to sign the sale and purchase agreement, and pay the rest of the 20% downpayment within 8 weeks of booking. Buyer's stamp duty, and any additional buyer's stamp duty, is due within 14 days of signing.</li>
</ol>
<p>When indicative prices are out, register with us and we'll send you an estimated price for every unit that fits your budget, ranked, so you can choose quickly when your number is called.</p>
""",
  "sources": ["fp_jv", "fp_fht", "ura_tx"]},
 {"slug": 'stamp-duties-explained', "group": 'private', "icon": 'receipt', "checked": '31 Dec 2026', "title": 'Stamp duties when you buy or sell a home: BSD, ABSD and SSD', "short": 'Stamp duties: BSD, ABSD, SSD', "summary": "Every buyer pays Buyer's Stamp Duty. Some buyers also pay Additional Buyer's Stamp Duty, depending on citizenship and how many homes they own. A private home sold within 3 or 4 years of buying it attracts Seller's Stamp Duty.", "body": """
<h2>Buyer's Stamp Duty (BSD): every buyer pays it</h2>
<p>BSD is charged in bands on the purchase price or the market value, whichever is higher, and rounded down to the nearest dollar.</p>
<table><thead><tr><th>Part of the price</th><th>BSD rate</th></tr></thead><tbody>
<tr><td>First $180,000</td><td>1%</td></tr><tr><td>Next $180,000</td><td>2%</td></tr><tr><td>Next $640,000</td><td>3%</td></tr>
<tr><td>Next $500,000</td><td>4%</td></tr><tr><td>Next $1,500,000</td><td>5%</td></tr><tr><td>Above $3,000,000</td><td>6%</td></tr></tbody></table>
<p>For example, a $1,800,000 home has BSD of $59,600: $1,800 + $3,600 + $19,200 + $20,000 + $15,000.</p>

<h2>Additional Buyer's Stamp Duty (ABSD): depends on who is buying</h2>
<p>ABSD is paid on top of BSD, also on the higher of the price or market value. These are the rates for purchases from 27 April 2023.</p>
<table><thead><tr><th>Buyer</th><th>First home</th><th>Second home</th><th>Third and later</th></tr></thead><tbody>
<tr><td>Singapore Citizen</td><td>None</td><td>20%</td><td>30%</td></tr>
<tr><td>Singapore PR</td><td>5%</td><td>30%</td><td>35%</td></tr>
<tr><td>Foreigner</td><td>60%</td><td>60%</td><td>60%</td></tr>
<tr><td>Company (entity)</td><td>65%</td><td>65%</td><td>65%</td></tr></tbody></table>
<p>When people buy together, the highest rate among them applies to the whole purchase. For example, a Citizen buying a second home with a PR buying a first home pays 20%.</p>

<h2>Upgrading? You may get the ABSD back</h2>
<ul>
<li><b>Married couples</b> with at least one Citizen spouse who buy a second home together can claim the ABSD back if they sell their first home within 6 months. The 6 months count from the purchase of a completed home, or from the TOP or CSC (whichever is earlier) of an uncompleted one. You still pay the ABSD first, within the stamping deadline.</li>
<li><b>Single Citizens aged 55 and above</b> buying a cheaper replacement home (purchases from 16 February 2024) can claim a refund on similar terms.</li>
<li><b>HDB flats and new ECs</b>: buyers don't pay ABSD if any joint buyer is a Citizen, because they already have to sell their first home within 6 months.</li>
</ul>
<p>Every condition must be met, or the refund is refused. Start marketing your first home early.</p>

<h2>When stamp duty is due</h2>
<p>BSD and any ABSD must be paid within 14 days of signing, which for a resale home is when you exercise the Option to Purchase. CPF savings can be used for stamp duty, but you usually pay in cash first and ask CPF to refund you.</p>

<h2>Seller's Stamp Duty (SSD): selling a private home too soon</h2>
<p>SSD is charged on the higher of the selling price or market value if you sell within the holding period. The rates depend on when you bought.</p>
<table><thead><tr><th>Sold within</th><th>Bought on or after 4 Jul 2025</th><th>Bought 11 Mar 2017 to 3 Jul 2025</th></tr></thead><tbody>
<tr><td>1 year</td><td>16%</td><td>12%</td></tr><tr><td>2 years</td><td>12%</td><td>8%</td></tr>
<tr><td>3 years</td><td>8%</td><td>4%</td></tr><tr><td>4 years</td><td>4%</td><td>None</td></tr></tbody></table>
<p>The holding period runs from the date you accepted the Option to Purchase (or signed the Sale and Purchase Agreement) to the date your buyer accepts your Option. HDB flats and ECs aren't affected in practice, because their minimum occupation period is longer.</p>
<p>Work out your own figures with our <a href="../calculators.html#stamp-duty-calc">stamp duty calculator</a>, and see what you'd take home after any SSD with our <a href="../calculators.html#proceeds-calc">sale proceeds calculator</a>.</p>
""", "sources": ['iras_rates', 'iras_absd', 'iras_couple', 'iras_seniors', 'mnd_absd', 'iras_ssd', 'mas_ssd25', 'cpf_sd']},
 {"slug": 'how-much-can-you-borrow-private-property', "group": 'private', "icon": 'bank', "checked": '31 Dec 2026', "title": 'How much can you borrow for a private home?', "short": 'How much you can borrow', "summary": 'Two limits decide your bank loan: the loan-to-value limit caps the loan against the price, and the Total Debt Servicing Ratio caps your monthly debts at 55% of your income. Whichever is lower sets your budget.', "body": """
<h2>Limit 1: the loan-to-value (LTV) limit</h2>
<p>This caps the loan as a share of the price or valuation. It falls with every housing loan you already have.</p>
<table><thead><tr><th>Housing loans you already have</th><th>Maximum loan</th><th>Minimum cash down payment</th></tr></thead><tbody>
<tr><td>None</td><td>75%</td><td>5%</td></tr>
<tr><td>One</td><td>45%</td><td>25%</td></tr>
<tr><td>Two or more</td><td>35%</td><td>25%</td></tr></tbody></table>
<p>The limits drop to 55%, 25% and 15% if the loan runs more than 30 years for a private home, or past age 65. With a 55% first loan, the cash part rises to 10%. The rest of the down payment can come from cash or your CPF Ordinary Account. The longest loan for a private home is 35 years.</p>

<h2>Limit 2: the Total Debt Servicing Ratio (TDSR)</h2>
<p>All your monthly debt payments, including the new home loan, car loans and other credit, must stay within 55% of your gross monthly income.</p>
<p>The bank doesn't use today's interest rate for this check. It uses at least 4% a year for a home loan, so your budget still holds if rates rise.</p>
<p>For example, a household earning $10,000 a month with no other debts can spend up to $5,500 a month on the loan. At 4% over 30 years, that supports a loan of about $1.15 million. Car loans and other debts reduce this.</p>

<h2>HDB flats and new ECs have one more limit</h2>
<p>For an HDB flat or a new EC bought from the developer, the home loan instalment alone can't exceed 30% of gross monthly income. This is the Mortgage Servicing Ratio.</p>

<h2>Before you look at homes</h2>
<ul>
<li>Get an In-Principle Approval from a bank. It shows the loan the bank is prepared to give you.</li>
<li>Work out the cash you need on day one: the booking or option fee and stamp duty.</li>
<li>Check your figures with our <a href="../calculators.html#afford-calc">borrowing limit calculator</a>.</li>
</ul>
""", "sources": ['mas_ltv', 'mas_macro', 'mas_floor', 'moneysense', 'financing']},
 {"slug": 'who-can-buy-an-ec', "group": 'private', "icon": 'family', "checked": '31 Dec 2026', "title": 'Who can buy a new executive condo, and the rules after you buy', "short": 'Who can buy an EC', "summary": "New ECs are sold only to Singaporean households that meet an income ceiling and don't own private property. The income ceiling and the rules after you buy depend on when the EC's land tender closed, so check which rules apply to the project you want.", "body": """
<h2>Who can buy</h2>
<ul>
<li><b>Citizenship</b>: you must be a Singapore Citizen, with at least one other Citizen or PR in the application. Two to four singles buying together must all be Citizens.</li>
<li><b>Who you buy with</b>: your fiancé(e), your spouse and children, your parents and siblings, your children under your custody if you're widowed or divorced, or orphaned siblings.</li>
<li><b>Age</b>: at least 21, or at least 35 for singles buying together.</li>
<li><b>Income</b>: household income within the ceiling for that EC (below).</li>
<li><b>No private home</b>: no one in the application can own a private home in Singapore or overseas, or have sold one in the last 30 months.</li>
<li><b>HDB owners</b> can buy once their flat's minimum occupation period is over, but must sell the flat within 6 months of completing the EC purchase.</li>
<li><b>Earlier subsidies</b>: if you've bought a subsidised flat or EC before, you're a second-timer and may pay a resale levy. Anyone who has had two housing subsidies can't buy.</li>
</ul>

<h2>The income ceiling: $16,000 or $18,000</h2>
<p>The ceiling is $18,000 a month for new units in ECs whose land tender closed on or after 24 August 2026. It stays at $16,000 for ECs on land sold before that, which covers the ECs on sale today.</p>

<h2>After you buy: 5 or 10 years</h2>
<table><thead><tr><th></th><th>Land tender closed before 8 May 2026</th><th>Land tender closed on or after 8 May 2026</th></tr></thead><tbody>
<tr><td>Minimum occupation period (from TOP)</td><td>5 years</td><td>10 years</td></tr>
<tr><td>Sell to anyone, including foreigners</td><td>After 10 years</td><td>After 15 years</td></tr>
<tr><td>Deferred Payment Scheme</td><td>Developer may offer it</td><td>Not available</td></tr>
<tr><td>Units for first-timers</td><td>70% in the first month</td><td>90% for the first 2 years</td></tr></tbody></table>
<p>During the minimum occupation period you must live in the unit, and you can't sell it on the open market, rent out the whole unit, or buy a private home.</p>
<p>ECs on sale now, such as Wynwood Grand in Woodlands, are on land sold before 8 May 2026, so they follow the older rules. Always check the land tender date for the project you're considering.</p>
<p>Use the quick eligibility check on our <a href="../executive-condominiums.html">EC page</a>, then confirm with the developer before you book.</p>
""", "sources": ['hdb_ec_elig', 'hdb_ec_after', 'gov_ndr26', 'hdb_ec_sites', 'edgeprop_ec26', 'dbs_ec']},
 {"slug": 'buying-a-new-launch-step-by-step', "group": 'launch', "icon": 'steps', "checked": '31 Dec 2026', "title": 'Buying a new launch condo, step by step', "short": 'Buying a new launch, step by step', "summary": 'You pay a booking fee for an Option to Purchase, sign within about five weeks, and bring your payment to 20% within 8 weeks. The rest is paid in stages as the building goes up, mostly from your bank loan.', "body": """
<h2>1. Before you book</h2>
<ul>
<li>Get an In-Principle Approval from a bank, so you know your loan.</li>
<li>Read the developer's project information (the PDI) before you pay. For projects launched from 31 December 2026, and unsold units in earlier projects, the developer must give it to you before taking the booking fee. You lose nothing if you walk away after reading it.</li>
<li>Have the cash ready for the booking fee and stamp duty.</li>
</ul>

<h2>2. Book the unit</h2>
<p>You pay a booking fee, usually 5% of the price and in cash, and the developer gives you an Option to Purchase.</p>

<h2>3. Sign within about five weeks</h2>
<ul>
<li>The developer sends the Sale and Purchase Agreement within 2 weeks of the Option.</li>
<li>You then have 3 weeks to sign it. If you don't sign in time, the Option lapses and the developer can keep 25% of the booking fee.</li>
<li>The next 15% of the price is due within 8 weeks of the Option date, bringing you to 20%. It can come from cash or CPF, within your loan limits.</li>
</ul>

<h2>4. Pay stamp duty within 14 days</h2>
<p>Buyer's Stamp Duty, and any Additional Buyer's Stamp Duty, is due within 14 days of signing. See our <a href="stamp-duties-explained.html">stamp duty guide</a>.</p>

<h2>5. Pay in stages as it's built</h2>
<table><thead><tr><th>Stage</th><th>Share of the price</th></tr></thead><tbody>
<tr><td>Booking fee and signing</td><td>20%</td></tr>
<tr><td>Foundation work</td><td>10%</td></tr>
<tr><td>Reinforced concrete framework</td><td>10%</td></tr>
<tr><td>Partition walls</td><td>5%</td></tr>
<tr><td>Roofing and ceiling</td><td>5%</td></tr>
<tr><td>Door and window frames, wiring, plastering and plumbing</td><td>5%</td></tr>
<tr><td>Car park, roads and drains</td><td>5%</td></tr>
<tr><td>Temporary Occupation Permit (TOP)</td><td>25%</td></tr>
<tr><td>Completion, after the Certificate of Statutory Completion</td><td>15%</td></tr></tbody></table>
<p>Your bank pays each stage as it comes due, so your monthly instalments start small and grow as the building goes up. The biggest jumps come at TOP and completion.</p>

<h2>6. Get your keys</h2>
<p>At TOP you collect your keys. The developer must fix defects in your unit reported within 12 months of handover, and maintenance charges start around the same time.</p>
<p>New ECs follow the same stages. For EC sites sold from 8 May 2026, the developer can no longer let you defer payments until TOP. See <a href="who-can-buy-an-ec.html">who can buy an EC</a>.</p>
""", "sources": ['ura_buy', 'ura_otp', 'ura_reissue', 'ura_hdr26', 'ura_stages', 'pg_pps', 'iras_absd']},
]
