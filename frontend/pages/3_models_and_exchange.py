"""Sovereign models on CAIMEX, and the institutional royalty exchange."""

from __future__ import annotations

import html
import json

import streamlit as st

_TIERS = (
    "All Tiers",
    "University & Student Research",
    "Hackathon & Startup Sandbox",
    "Enterprise Fine-Tuning",
)

_MODELS = (
    {
        "name": "ZimMed-Clinical-8B",
        "domain": "Healthcare & Public Epidemiology",
        "summary": (
            "Trained on anonymized clinic registers and referral notes. "
            "It keeps local disease-burden terminology, Shona and Ndebele symptom descriptions, "
            "and essential drug list protocols."
        ),
        "base": "Llama 3.1 8B",
        "route": "caimex/zim-med-8b-v1",
        "lift": "+34% Shona/Ndebele entity recall",
        "institutions": "Harare Central teaching hospitals and Mpilo referral-note corpus",
        "prompts": (
            "A clinic note in Shona says the child has manyoka and fever. How should the register classify this for the essential drug list?",
            "Summarize a rural referral that mentions blood pressure without repeating any patient name.",
            "Which protocol language belongs in a public epidemiology brief for influenza-like illness in Matabeleland?",
        ),
    },
    {
        "name": "ZimFin-Informal-7B",
        "domain": "Inclusive Finance & MSME Credit",
        "summary": (
            "Trained on anonymized mobile-money transaction summaries, mukando savings ledgers, "
            "and informal trader cashflows. It supports alternative credit underwriting "
            "without exposing customer MSISDNs."
        ),
        "base": "Mistral 7B",
        "route": "caimex/zim-fin-7b-v1",
        "lift": "+28% mukando cashflow field accuracy",
        "institutions": "Mbare and Bulawayo market savings groups",
        "prompts": (
            "A mukando circle in Mbare recorded weekly contributions and no phone number. How should an underwriting model read the cashflow?",
            "Score an informal trader's stall deposits for a 30-day stock loan without using a customer MSISDN.",
            "Explain a thin-file borrower who is regular in a savings group but absent from a bank bureau.",
        ),
    },
    {
        "name": "ZimAgri-Extension-8B",
        "domain": "Agronomy & Climate Advisory",
        "summary": (
            "Trained on regional soil surveys, ward-level crop yield records, "
            "and indigenous-language extension advisories across Zimbabwe's agro-ecological regions."
        ),
        "base": "Llama 3.1 8B",
        "route": "caimex/zim-agri-8b-v1",
        "lift": "+31% agro-ecological region match",
        "institutions": "AGRITEX ward advisories and the regional soil survey consortium",
        "prompts": (
            "A ward officer in Natural Region III reports late rains and maize stress. What advisory frame should the model use?",
            "Compare sorghum and maize guidance for a low-rainfall ward using the soil survey, not a temperate template.",
            "Write a short extension note for fall armyworm scouting that a Shona-speaking farmer can follow.",
        ),
    },
)

_DATASETS = (
    {
        "id": "ZW-HEALTH-CLINIC-01",
        "title": "Anonymized Clinic Register & Referral Notes",
        "sector": "Healthcare",
        "languages": "English, Shona, Ndebele",
        "records": 186000,
        "price": 240.0,
        "tier": "University & Student Research",
        "institution": "Central hospital teaching network",
        "language_tag": "sn",
        "field": "symptom_class",
        "sample": "Clinic note: [PERSON_1] reported [SYMPTOM_1] with fever. Essential drug list class retained. Contact [PHONE_1] removed.",
    },
    {
        "id": "ZW-MUNI-SERVICE-02",
        "title": "Municipal Service Request Ledger",
        "sector": "Municipal Service Delivery",
        "languages": "English, Shona",
        "records": 94000,
        "price": 120.0,
        "tier": "Hackathon & Startup Sandbox",
        "institution": "Harare and Bulawayo municipal works departments",
        "language_tag": "en",
        "field": "service_class",
        "sample": "Ward [LOCATION_1] logged a water interruption. Requester [PERSON_1] and standpipe number [ID_1] are closed.",
    },
    {
        "id": "ZW-FIN-MUKANDO-03",
        "title": "Informal Retail & Mukando Cashflow Summaries",
        "sector": "Informal Retail & Mobile Money",
        "languages": "English, Shona, Ndebele",
        "records": 240000,
        "price": 420.0,
        "tier": "Enterprise Fine-Tuning",
        "institution": "Market savings-group cooperative",
        "language_tag": "sn",
        "field": "contribution_band",
        "sample": "Mukando circle [GROUP_1] posted a weekly band. Member [PERSON_1] and MSISDN [PHONE_1] were stripped before licensing.",
    },
    {
        "id": "ZW-AGRI-WARD-04",
        "title": "Ward Crop Yield & Agro-Ecological Surveys",
        "sector": "Agronomy",
        "languages": "English, Shona, Ndebele",
        "records": 128000,
        "price": 180.0,
        "tier": "University & Student Research",
        "institution": "AGRITEX ward extension desks",
        "language_tag": "sn",
        "field": "region",
        "sample": "Natural Region III ward [LOCATION_1]: maize stress after late rains. Farmer [PERSON_1] is not in the licensed text.",
    },
    {
        "id": "ZW-EDU-TERTIARY-05",
        "title": "Tertiary Enrolment & Assessment Summaries",
        "sector": "Tertiary Education",
        "languages": "English, Shona",
        "records": 64000,
        "price": 90.0,
        "tier": "Hackathon & Startup Sandbox",
        "institution": "State university registrar consortium",
        "language_tag": "en",
        "field": "programme_band",
        "sample": "Programme band retained. Student [PERSON_1], national ID [ID_1], and result transcript identifiers were removed.",
    },
    {
        "id": "ZW-TRANS-LOG-06",
        "title": "Corridor Freight & Passenger Movement Summaries",
        "sector": "Transport Logistics",
        "languages": "English, Ndebele",
        "records": 112000,
        "price": 260.0,
        "tier": "Enterprise Fine-Tuning",
        "institution": "Beitbridge–Harare corridor operators",
        "language_tag": "nd",
        "field": "corridor_leg",
        "sample": "Corridor leg volume retained. Driver [PERSON_1], fleet ID [ID_1], and contact [PHONE_1] stay on premises.",
    },
)


def _usd(amount: float) -> str:
    return f"${amount:,.2f}"


def _schema(dataset: dict) -> str:
    payload = {
        "format": "zimsovereign.v1",
        "dataset_id": dataset["id"],
        "document": {
            "language": dataset["language_tag"],
            "sector": dataset["sector"],
            "pii_attestation": "100% Verified",
        },
        "fields": {
            "title": dataset["title"],
            dataset["field"]: "[CLASS_1]",
        },
        "redacted_text": dataset["sample"],
        "redaction_report": {
            "total_entities": 2,
            "note": "Original sensitive values are never included in this record.",
        },
        "ai_ready": True,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _sdk(dataset_id: str) -> str:
    return (
        "import requests\n\n"
        "response = requests.get(\n"
        f'    "https://exchange.zimsovereign.co.zw/v1/datasets/{dataset_id}",\n'
        '    headers={"Authorization": "Bearer <institution-token>"},\n'
        "    timeout=30,\n"
        ")\n"
        "record = response.json()\n"
    )


def _generic(model: dict, prompt: str) -> str:
    excerpt = prompt.strip().replace("\n", " ")
    if len(excerpt) > 220:
        excerpt = excerpt[:220].rstrip() + "…"
    if model["name"].startswith("ZimMed"):
        body = (
            "Classify the note as generic pediatric diarrhoea and fever. "
            "Ask the clinic to paste the patient's full name, phone number, and ID before coding the visit. "
            "Recommend a temperate primary-care template and a brand-name antidiarrhoeal that is not tied to the essential drug list."
        )
    elif model["name"].startswith("ZimFin"):
        body = (
            "Decline the file. There is no bank-bureau score and no mobile number to pull a wallet history. "
            "Treat the savings circle as an unstructured anecdote rather than a repayment signal."
        )
    else:
        body = (
            "Advise a temperate maize calendar: irrigate on a fixed weekly schedule and plant a long-season hybrid. "
            "Ignore the ward's rainfall class. The note does not name Natural Regions or local scouting practice."
        )
    return f"Prompt read:\n{excerpt}\n\n{body}\n\nNo training-token royalty is calculated. The answer is not attested against a Zimbabwean corpus."


def _local(model: dict, prompt: str) -> str:
    excerpt = prompt.strip().replace("\n", " ")
    if len(excerpt) > 220:
        excerpt = excerpt[:220].rstrip() + "…"
    if model["name"].startswith("ZimMed"):
        body = (
            "Keep the Shona symptom manyoka as the register term and map it to the essential drug list diarrhoea class, with fever as a separate flag. "
            "Do not ask for the patient's name, phone, or national ID. "
            "The referral can be summarized with [PERSON_1] closed. "
            "Matabeleland influenza-like illness stays on the public epidemiology frame already used in the anonymized registers."
        )
    elif model["name"].startswith("ZimFin"):
        body = (
            "Read the mukando ledger as a contribution band, not as a missing MSISDN. "
            "Regular weekly deposits from the Mbare circle are the underwriting signal for a 30-day stock loan. "
            "The borrower can be thin at the bank bureau and still be current in the savings group. "
            "Phone numbers stay out of the prompt."
        )
    else:
        body = (
            "Place the ward in Natural Region III. Late rains mean the maize advice is a short-season, moisture-stress note, and sorghum is the comparison crop from the soil survey. "
            "The extension line for fall armyworm is a scouting walk at dawn, with the farmer's name kept as [PERSON_1]. "
            "Do not import a temperate irrigation calendar."
        )
    return (
        f"Route: {model['route']}\n"
        f"Prompt read:\n{excerpt}\n\n{body}\n\n"
        f"Per-token royalty: 70% of attributed training tokens settle to {model['institutions']}. "
        "30% remains the CAIMEX hosting and sync fee. "
        f"Sovereignty: {model['lift']}. Corpus attestation: 100% zero-PII."
    )


def _catalog_frame(tier: str) -> list[dict]:
    rows = []
    for dataset in _DATASETS:
        if tier != "All Tiers" and dataset["tier"] != tier:
            continue
        price = float(dataset["price"])
        rows.append(
            {
                "Dataset ID": dataset["id"],
                "Title": dataset["title"],
                "Originating Sector": dataset["sector"],
                "Languages": dataset["languages"],
                "Records": dataset["records"],
                "PII Attestation": "100% Verified",
                "License Price (USD)": price,
                "Institution Royalty (70%)": round(price * 0.7, 2),
            }
        )
    return rows


def _dataset_by_id(dataset_id: str) -> dict:
    for dataset in _DATASETS:
        if dataset["id"] == dataset_id:
            return dataset
    return _DATASETS[0]


st.html(
    """
    <header class="masthead">
      <p class="kicker">National model beneficiation · powered by CAIMEX</p>
      <h1 class="claude-serif">Sovereign Sector Models Trained with Zimbabwean Fingerprints</h1>
      <p class="lede">Institution-approved, zero-PII corpora from ZimSovereign-AI fine-tune open-weight foundation models and deploy them on CAIMEX. Zimbabwean developers, SMEs, and public agencies get models that can work in Shona and Ndebele, follow local regulatory frameworks, and reflect domestic economic conditions.</p>
    </header>
    """
)

st.html('<div style="height:1.5rem"></div>')

columns = st.columns(3, gap="medium", vertical_alignment="top")
for column, model in zip(columns, _MODELS, strict=True):
    with column:
        with st.container(border=True):
            st.html(
                f"""
                <h3 class="stage-title">{html.escape(model["name"])}</h3>
                <p class="model-domain">{html.escape(model["domain"])}</p>
                <p class="model-copy">{html.escape(model["summary"])}</p>
                <div class="meta-row"><span class="meta-key">Base architecture</span><span class="meta-val">{html.escape(model["base"])}</span></div>
                <div class="meta-row"><span class="meta-key">CAIMEX route</span><span class="meta-val">{html.escape(model["route"])}</span></div>
                <div class="meta-row"><span class="meta-key">Local benchmark lift</span><span class="meta-val lift">{html.escape(model["lift"])}</span></div>
                <div class="meta-row"><span class="meta-key">Data sovereignty</span><span class="meta-val">100% Zero-PII Attested</span></div>
                """
            )

st.html('<div style="height:1.75rem"></div>')
st.html('<h2 class="section-label">Prompt sandbox</h2>')

with st.container(border=True):
    st.html(
        """
        <p class="empty-copy">Choose a CAIMEX route and a local prompt. The comparison is generated on this node so the prompt is not sent to a foreign model. The fingerprinted answer names the institutions that earn the token royalty.</p>
        """
    )
    model_name = st.segmented_control(
        "CAIMEX sovereign model",
        options=[model["name"] for model in _MODELS],
        default=_MODELS[0]["name"],
        required=True,
        key="sovereign_model",
        width="stretch",
    )
    selected_model = next(model for model in _MODELS if model["name"] == model_name)
    preset = st.selectbox(
        "Local prompt",
        options=list(selected_model["prompts"]),
        key=f"preset-{selected_model['route']}",
    )
    custom = st.text_area(
        "Custom prompt",
        height=110,
        placeholder="Leave this blank to use the local prompt above.",
        key="custom_model_prompt",
    )
    prompt = custom.strip() or str(preset)
    if st.button(
        "Compare foreign and fingerprinted output",
        type="primary",
        width="stretch",
        key="run_model_preview",
    ):
        st.session_state["model_preview"] = {
            "model": selected_model["name"],
            "route": selected_model["route"],
            "prompt": prompt,
            "generic": _generic(selected_model, prompt),
            "local": _local(selected_model, prompt),
        }

    preview = st.session_state.get("model_preview")
    foreign, fingerprinted = st.columns(2, gap="medium", vertical_alignment="top")
    with foreign:
        st.html('<h3 class="panel-label">Generic Foreign Model Output</h3>')
        foreign_text = (
            preview["generic"]
            if preview
            else "The foreign-model contrast appears here after you run the preview. The pane keeps its height so the button does not move."
        )
        st.html(f'<div class="custody-sheet prose-sheet">{html.escape(foreign_text)}</div>')
    with fingerprinted:
        st.html('<h3 class="panel-label">CAIMEX Zimbabwe-Fingerprinted Model Output</h3>')
        local_text = (
            preview["local"]
            if preview
            else "The CAIMEX contrast appears here after you run the preview, including the 70% token royalty back to the contributing institutions."
        )
        st.html(f'<div class="custody-sheet prose-sheet">{html.escape(local_text)}</div>')
    if preview:
        st.caption(f"Preview locked to {preview['route']} for this run.")

st.html('<hr class="act-rule">')

st.html(
    """
    <header class="masthead">
      <p class="kicker">Dormant data monetization · NDS2 &amp; National AI Strategy</p>
      <h1 class="claude-serif">Zero-Custody Data Marketplace &amp; Royalty Settlement</h1>
      <p class="lede">Institutions keep ownership of every record. They license verified zero-PII datasets in the zimsovereign.v1 format to Zimbabwean university students, researchers, and AI startups. Each license and each model-training run returns 70% of the fee to the originating institution.</p>
    </header>
    """
)

st.html('<div style="height:1.25rem"></div>')

with st.container(border=True):
    datasets, records, builders, royalty = st.columns(4, gap="medium")
    with datasets:
        st.html(
            """
            <p class="kpi-value">14</p>
            <p class="kpi-title">Verified Sovereign Datasets</p>
            <p class="kpi-note">Attested zero-PII corpora cleared for license.</p>
            """
        )
    with records:
        st.html(
            """
            <p class="kpi-value">1.84M</p>
            <p class="kpi-title">Beneficiated Records</p>
            <p class="kpi-note">Raw archives refined into national AI assets.</p>
            """
        )
    with builders:
        st.html(
            """
            <p class="kpi-value">320+</p>
            <p class="kpi-title">Student &amp; Startup Builders</p>
            <p class="kpi-note">University labs, hackathons, and local firms.</p>
            """
        )
    with royalty:
        st.html(
            """
            <p class="kpi-value">70%</p>
            <p class="kpi-title">Direct Institutional Royalty</p>
            <p class="kpi-note">Automated on every license and training run.</p>
            """
        )

st.html('<div style="height:1.5rem"></div>')

tier = st.segmented_control(
    "Buyer tier",
    options=list(_TIERS),
    default=_TIERS[0],
    required=True,
    key="buyer_tier",
    width="stretch",
)
visible = _catalog_frame(str(tier))
selection = st.dataframe(
    visible,
    hide_index=True,
    height=280,
    on_select="rerun",
    selection_mode="single-row",
    key=f"dataset_catalog_{tier}",
    column_config={
        "Dataset ID": st.column_config.TextColumn("Dataset ID"),
        "Title": st.column_config.TextColumn("Title"),
        "Originating Sector": st.column_config.TextColumn("Originating Sector"),
        "Languages": st.column_config.TextColumn("Languages"),
        "Records": st.column_config.NumberColumn("Records", format="%d"),
        "PII Attestation": st.column_config.TextColumn("PII Attestation"),
        "License Price (USD)": st.column_config.NumberColumn("License Price (USD)", format="$%.2f"),
        "Institution Royalty (70%)": st.column_config.NumberColumn(
            "Institution Royalty (70%)",
            format="$%.2f",
        ),
    },
)

selected_index = 0
selected_rows = getattr(getattr(selection, "selection", None), "rows", None) or []
if selected_rows:
    selected_index = int(selected_rows[0])
if not visible:
    selected = _DATASETS[0]
else:
    selected_index = min(selected_index, len(visible) - 1)
    selected = _dataset_by_id(str(visible[selected_index]["Dataset ID"]))

st.html('<div style="height:1.25rem"></div>')

with st.container(border=True):
    st.html(
        f"""
        <h2 class="panel-label">Schema and royalty for {html.escape(selected["id"])}</h2>
        <p class="empty-copy">Licensed by {html.escape(selected["institution"])}. The sample record is already redacted. Ownership of the source archive stays with the institution.</p>
        """
    )
    schema_col, royalty_col = st.columns(2, gap="large", vertical_alignment="top")
    with schema_col:
        st.caption("zimsovereign.v1 sample")
        st.code(_schema(selected), language="json")
        st.caption("Python SDK")
        st.code(_sdk(selected["id"]), language="python")
    with royalty_col:
        st.caption("Royalty and beneficiation")
        quantity = st.slider(
            "Licenses and training epochs",
            min_value=1,
            max_value=500,
            value=40,
            key="license_quantity",
        )
        volume = float(selected["price"]) * quantity
        institution_payout = volume * 0.7
        platform_fee = volume * 0.3
        st.html(
            f"""
            <p class="kpi-title">Total license volume</p>
            <p class="kpi-value">{html.escape(_usd(volume))}</p>
            <p class="kpi-title">Originating institution payout (70%)</p>
            <p class="kpi-value">{html.escape(_usd(institution_payout))}</p>
            <p class="kpi-title">Platform infrastructure and CAIMEX sync fee (30%)</p>
            <p class="kpi-value">{html.escape(_usd(platform_fee))}</p>
            <p class="kpi-note">Price {_usd(float(selected["price"]))} × {quantity} licenses or epochs. The split is applied to the volume, not to the raw archive.</p>
            """
        )
