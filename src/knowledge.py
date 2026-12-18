# Knowledge guides: written in our own words from the official sources listed with each guide.
# Re-check figures against the sources whenever rules change, and update CHECKED.

CHECKED = "8 Dec 2026"

GROUPS = [
    ("buy", "Buying an HDB flat"),
    ("sell", "Selling an HDB flat"),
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
]
