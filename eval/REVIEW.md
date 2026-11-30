# Review the provisional labels

Reviewer: **independent human review pending**. These source summaries and draft labels were prepared for review. Read the frozen source before changing labels; reviewing the predictions first can bias annotation.

Use `eval/ANNOTATION_POLICY.md` for definitions. Edit `gold_foas.json` only after deciding the complete label set. For each reviewed case, record your reviewer name and set `review_state` to `human_reviewed`. Rerun evaluation after any edit.

## grants_355678: 2024 HERO Appendix E: NASA Human Research Program Flagship2 Opportunity

Source: https://www.grants.gov/search-results-detail/355678

Frozen input: `snapshots/grants_355678.json`

Split: `previously_seen`

**Program text for review**

New NASA Research Announcement 80JSC024NA001-FLAGSHIP2 Research and Technology Development to Support Crew Health and Performance in Space Exploration Missions
NASA’s Human Research Program (HRP) has released solicited research response area NRA 80JSC024NA001-FLAGSHIP2 “NASA Research and Technology Development to Support Crew Health and Performance in Space Exploration Missions” that solicits applied research in support of HRP goals and objectives. This response area is Appendix E of the Human Exploration Research Opportunities (HERO) NRA (80JSC024NA001).
Proposals are solicited by NASA in the area of:
· EVA Prebreathe and Exploration Atmosphere
· Venous Thrombosis Concern during Spaceflight
Appendix E of the HERO NRA and associated documentation can be found at:
https://tinyurl.com/HERO24-FLAGSHIP2
The HERO NRA including all open appendices is available through the NASA Research Opportunities homepage at:
https://tinyurl.com/HERO24OVERVIEW
.
A virtual Pre-Proposers Conference is scheduled for
August 14, 2024, 2pm ET

**Draft labels and reasons**

Gold draft: `[]` / abstain.

Scope decisions: Crew physiology: EVA prebreathe, exploration atmosphere and venous thrombosis in spaceflight. These are outside the compact ontology; generic human health is not population/public health.

**Administrative text for context**

August 22, 2024, 10am ET.
More details are posted alongside this solicitation on NSPIRES. Appendix E Step-1 proposals are due
August 26, 2024, 5pm ET
. Invited Appendix E Step-2 proposals are due
November 22, 2024, 5pm ET
.
All categories of United States (U.S.) institutions are eligible to submit proposals in response to the NRA. Principal Investigators may collaborate with universities, Federal Government laboratories, the private sector, and state and local government laboratories. In all such arrangements, the applying entity is expected to be responsible for administering the project according to the management approach presented in the proposal. NASA’s policy is to conduct research with non-U.S. organizations on a cooperative, no exchange-of-funds basis.
Unrestricted (i.e., open to any type of entity above), subject to any clarification in text field entitled "Additional Information on Eligibility"
All categories of U.S. institutions are eligible to submit proposals in response to this NRA (see solicitation for details). NASA's policy regarding non-U.S. organizations is to conduct research on a cooperative, no exchange of funds basis (see solicitation for details). Proposers must be affiliated with an institution at https://nspires.nasaprs.com.

## grants_363602: BJA FY 2026 Public Safety and Mental Health Initiative

Source: https://www.grants.gov/search-results-detail/363602

Frozen input: `snapshots/grants_363602.json`

Split: `previously_seen`

**Program text for review**

This is a notice of funding opportunity (NOFO) for the BJA FY2026 Public Safety and Mental Health Initiative (PSMHI). This opportunity supports comprehensive service networks addressing untreated mental illness and substance use to reduce the burden of on law enforcement and the justice system; restore order in communities affected by homelessness, mental illness, and substance use; decrease recidivism; reduce crime; and improve overall public safety and restore confidence in public spaces.
This initiative supports coordinated, direct intervention efforts across public safety, justice, mental health, and substance use agencies to increase access to mental health and substance use treatment through civil commitment, institutional treatment, and step-down approaches from pre-arrest through reentry, using accountability measures that ensure compliance with treatment plans. This program moves beyond temporary interventions by supporting appropriate institutional care and civil commitment processes, when appropriate, for individuals unable to care for themselves.

**Draft labels and reasons**

- `domain.mental_health` — Mental-health treatment is the central funded service, even though this is a justice/service grant rather than basic research.
  Source passage: “mental health and substance use treatment”

Scope decisions: Do not infer clinical trials from the word intervention or community engagement from service networks alone.

**Administrative text for context**

County governments
Native American tribal governments (Federally recognized)
Native American tribal organizations (other than Federally recognized tribal governments)
State governments
Special district governments
City or township governments
Others (see text field entitled "Additional Information on Eligibility" for clarification)
Other units of local government; Nonprofit or for-profit mental health agencies or other non-governmental applicants are eligible to apply only if they meet two requirements: (1) The applicant is designated by the state mental health authority to provide services as a unit of the state or local government. (2) The applicant should attach documentation to support this designation

## grants_364068: Artificial Intelligence, Formal Methods, and Mathematical Reasoning (AIMing)

Source: https://www.grants.gov/search-results-detail/364068

Frozen input: `snapshots/grants_364068.json`

Split: `previously_seen`

**Program text for review**

The Artificial Intelligence, Formal Methods, and Mathematical Reasoning (AIMing) program seeks to support research at the interface of innovative computational and artificial intelligence (AI) technologies and new strategies/technologies in mathematical reasoning to automate knowledge discovery. Mathematical reasoning is a central ability of human intelligence that plays an important role in knowledge discovery. In the last decades, both the mathematics and computer science communities have contributed to research in machine-assisted mathematical reasoning, encompassing conjecture, proof, and verification. This has been in the form of both formal methods and interactive theorem provers, as well as using techniques from artificial intelligence. Recent technological advances have led to a surge of interest in machine-assisted mathematical reasoning from the mathematical sciences, formal methods, and AI communities. In turn, advances in this field have potential impact on research in AI.

**Draft labels and reasons**

- `domain.ai` — Mathematical reasoning is explicitly investigated through AI technologies.
  Source passage: “artificial intelligence (AI) technologies”

Scope decisions: Formal methods and mathematics have no separate concept in this ontology.

**Administrative text for context**

Funding Opportunity is Archived, Proposals are not accepted
Others (see text field entitled "Additional Information on Eligibility" for clarification)
*Who May Submit Proposals: Proposals may only be submitted by the following:
-null
-Non-profit, non-academic organizations: Independent museums, observatories, research laboratories, professional societies and similar organizations located in the U.S. that are directly associated with educational or research activities.
-Institutions of Higher Education (IHEs) - Two- and four-year IHEs (including community colleges) accredited in, and having a campus located in the US, acting on behalf of their faculty members.
*Who May Serve as PI:
As of the date the proposal is submitted, any PI, co-PI, or senior/key personnel must hold either:
&middot;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; a tenured or tenure-track position,&nbsp;or
&middot;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; a primary, full-time, paid appointment in a research or teaching position
at a US-based campus of an organization eligible to submit to this solicitation (see above), with exceptions granted for family or medical leave, as determined by the submitting organization. Individuals with&nbsp;primary&nbsp;appointments at for-profit non-academic organizations or at overseas branch campuses of U.S. institutions of higher education are not eligible.

## grants_353936: Mathematical Foundations of Artificial Intelligence (MFAI)

Source: https://www.grants.gov/search-results-detail/353936

Frozen input: `snapshots/grants_353936.json`

Split: `newly_selected`

**Program text for review**

Machine Learning and Artificial Intelligence (AI) are enabling extraordinary scientific breakthroughs in fields ranging from protein folding, natural language processing, drug synthesis, and recommender
systems to the discovery of novel engineering materials and products. These achievements lie at the confluence of mathematics, statistics, engineering and computer science, yet a clear explanation of the remarkable power and also the limitations of such AI systems has eluded scientists from all disciplines. Critical foundational gaps remain that, if not properly addressed, will soon limit advances in machine learning, curbing progress in artificial intelligence. It appears increasingly unlikely that these critical gaps can be surmounted with increased computational power and experimentation alone. Deeper mathematical understanding is essential to ensuring that AI can be harnessed to meet the future needs of society and enable broad scientific discovery, while forestalling the unintended consequences of a disruptive technology.
The National Science Foundation Directorates for Mathematical and Physical Sciences (MPS), Computer and Information Science and Engineering (CISE), Engineering (ENG), and Social, Behavioral and Economic Sciences (SBE) will jointly sponsor research collaborations consisting of mathematicians, statisticians, computer scientists, engineers, and social and behavioral scientists focused on the mathematical and theoretical foundations of AI. Research activities should focus on the most challenging mathematical and theoretical questions aimed at understanding the capabilities, limitations, and emerging properties of AI methods as well as the development of novel, and mathematically grounded, design and analysis principles for the current and next generation of AI approaches.
Specific research goals include: establishing a fundamental mathematical understanding of the
factors determining the
capabilities and limitations of
current
and emerging
generation
s
of
AI systems,
including, but not limited to, foundation models, generative models, deep learning, statistical learning, federated learning, and other evolving paradigms; the development of mathematically grounded design and analysis principles for the current and next generations of AI systems; rigorous approaches for characterizing and validating machine learning algorithms and their predictions; research enabling provably reliable, translational, general-purpose AI systems and algorithms; e
ncouragement of new collaborations
in this interdisciplinary research community and between institution
s.
The overall goal is to establish innovative and principled design and analysis approaches for AI technology using creative yet theoretically grounded mathematical and statistical frameworks, yielding explainable and interpretable models that can enable sustainable, socially responsible, and trustworthy AI.

**Draft labels and reasons**

- `domain.ai` — AI foundations are the substantive research objective.
  Source passage: “mathematical and theoretical foundations of AI”

Scope decisions: Natural language processing is a motivating example of earlier AI successes, not an explicitly proposed method or program focus. Generic interdisciplinary collaboration is not community engagement.

**Administrative text for context**

Others (see text field entitled "Additional Information on Eligibility" for clarification)
*Who May Submit Proposals: Proposals may only be submitted by the following:
-Non-profit, non-academic organizations: Independent museums, observatories, research laboratories, professional societies and similar organizations located in the U.S. that are directly associated with educational or research activities.
-Institutions of Higher Education (IHEs) - Two- and four-year IHEs (including community colleges) accredited in, and having a campus located in the US, acting on behalf of their faculty members.
*Who May Serve as PI:
As of the date the proposal is submitted, any PI, co-PI, or senior/key personnel must hold either:&nbsp;
a tenured or tenure-track position, or&nbsp;
a primary, full-time, paid appointment in a research or teaching position&nbsp;
at a US-based campus of an organization eligible to submit to this solicitation (see above), with exceptions granted for family or medical leave, as determined by the submitting organization. Individuals with primary appointments at for-profit non-academic organizations or at overseas branch campuses of U.S. institutions of higher education are not eligible.&nbsp;

## grants_359201: Advancing Research on Empirically-Supported Interventions for Older Adults Living with Serious Mental Illness (SMI) (R01 Clinical Trial Optional)

Source: https://www.grants.gov/search-results-detail/359201

Frozen input: `snapshots/grants_359201.json`

Split: `newly_selected`

**Program text for review**

The purpose of this notice of funding opportunity (NOFO) is to foster research that will inform and support the optimization, delivery, sustainability, and effectiveness of empirically-supported practices for addressing the mental health needs of older adults with serious mental illness (SMI). To this end, NIMH seeks applications that propose work that is focused on practice-relevant questions and conducted within and/or across settings where older adults with SMI are likely to be identified as needing care (e.g., primary care and geriatric specialty clinics, assisted living and long-term care facilities, and community centers). Applications may propose research related to adapting, optimizing, and implementing efficacious treatment and services interventions and strategies to improve clinical and functional outcomes among aging populations; examining mutable factors that impact fair and impartial mental health care access, utilization, quality, and outcomes and may serve as targets for intervention development for older adults with SMI; and developing and testing innovative treatment and service interventions that address barriers to accessing quality mental health care. Projects may also focus on systems-level factors and approaches for addressing SMI and improving access to evidence-based interventions in later life, such as evaluation of health system policies and practices, interventions that facilitate care transitions and continuity across settings, and strategies to improve care linkages and coordination across systems.

**Draft labels and reasons**

- `domain.mental_health` — Mental illness is the central problem.
  Source passage: “mental health needs of older adults with serious mental illness”

- `population.older_adults` — Older adults are the target population.
  Source passage: “older adults with serious mental illness”

- `method.clinical_trial` — The notice explicitly permits clinical trials; optional funded methods qualify, prohibited methods do not.
  Source passage: “R01 Clinical Trial Optional”

- `theme.equity` — Investigating unequal access and outcomes is a substantive health-equity objective, despite different wording.
  Source passage: “fair and impartial mental health care access, utilization, quality, and outcomes”

Scope decisions: Do not label generic biomedical treatment as population/public health without a population-health objective.

**Administrative text for context**

Native American tribal organizations (other than Federally recognized tribal governments)
City or township governments
For profit organizations other than small businesses
Special district governments
Private institutions of higher education
Independent school districts
Public housing authorities/Indian housing authorities
State governments
Native American tribal governments (Federally recognized)
Nonprofits having a 501(c)(3) status with the IRS, other than institutions of higher education
Others (see text field entitled "Additional Information on Eligibility" for clarification)
County governments
Nonprofits that do not have a 501(c)(3) status with the IRS, other than institutions of higher education
Small businesses
Public and State controlled institutions of higher education
Refer to Section III. Eligibility Information in the NOFO for additional information on eligibility.Foreign Organizations/International Collaborations:Non-domestic (non-U.S.) Entities (Foreign Organizations) are eligible to apply.Non-domestic (non-U.S.) components of U.S. Organizations are eligible to apply.Foreign components, as defined in the NIH Grants Policy Statement, are allowed.

## grants_363659: Incorporating Human Behavior in Epidemiological Models (IHBEM)

Source: https://www.grants.gov/search-results-detail/363659

Frozen input: `snapshots/grants_363659.json`

Split: `newly_selected`

**Program text for review**

The Incorporating Human Behavior in Epidemiological Models (IHBEM) program supports research that incorporates social and behavioral processes in mathematical epidemiological models. The program provides support for projects that involve integrated participation from the mathematical and social, behavioral, and economic sciences.

**Draft labels and reasons**

- `domain.public_health` — Epidemiological modeling is a population/public-health research topic; adjective variation should not change the semantic label.
  Source passage: “mathematical epidemiological models”

Scope decisions: Mathematical models alone do not imply causal inference or geospatial analysis.

**Administrative text for context**

Funding Opportunity is Archived, Proposals are not accepted
Others (see text field entitled "Additional Information on Eligibility" for clarification)
*Who May Submit Proposals: Proposals may only be submitted by the following:
-Institutions of Higher Education (IHEs): Two- and four-year IHEs (including community colleges) accredited in, and having a campus located in the US, acting on behalf of their faculty members. Special Instructions for International Branch Campuses of US IHEs: If the proposal includes funding to be provided to an international branch campus of a US institution of higher education (including through use of sub-awards and consultant arrangements), the proposer must explain the benefit(s) to the project of performance at the international branch campus, and justify why the project activities cannot be performed at the US campus.
*Who May Serve as PI:
There are no restrictions or limits.

## grants_363179: Public Wireless Supply Chain Innovation Fund Grant Program – Solutions for AI-Native RAN

Source: https://www.grants.gov/search-results-detail/363179

Frozen input: `snapshots/grants_363179.json`

Split: `newly_selected`

**Program text for review**

This NOFO is the fourth issued under NTIA’s Public Wireless Supply Chain Innovation Fund (PWSCIF or Innovation Fund). Titled “Solutions for AI-Native RAN,” the goal of this NOFO is to support the development of a secure compute environment to enable or leverage native artificial intelligence (“AI”) capabilities in the Radio Access Network (RAN) that generate revenue for operators, cost savings, and innovative third-party services, and demonstrate a business case for one or more services that leverage these capabilities, accelerating commercial deployments and the export of open, interoperable, and secure equipment.

**Draft labels and reasons**

- `domain.ai` — Develops AI-native radio-access-network capabilities.
  Source passage: “native artificial intelligence”

- `domain.cybersecurity` — Building a secure digital-compute environment is a central deliverable here, rather than generic submission security.
  Source passage: “development of a secure compute environment”

- `theme.translation` — Commercial deployment and a demonstrated business case are explicit program objectives.
  Source passage: “accelerating commercial deployments”

Scope decisions: Cybersecurity and translation are semantic judgments that particularly warrant independent review; no social population is inferred.

**Administrative text for context**

Others (see text field entitled "Additional Information on Eligibility" for clarification)
Applicants must demonstrate they are capable of developing and commercially selling and/or deploying a solution that leverages a secure compute environment to enable native AI capabilities in the RAN. The applicant must be organized under the laws of the United States or a State thereof, with its principal place of business in the United States. Eligibility requirements can be found in Section 2.2

## grants_361318: NLM Institutional Grants for Research Training in Biomedical Informatics, Data Science, and AI (T15 Independent Clinical Trial Not Allowed)

Source: https://www.grants.gov/search-results-detail/361318

Frozen input: `snapshots/grants_361318.json`

Split: `newly_selected`

**Program text for review**

The National Library of Medicine (NLM) invites applications for innovative predoctoral and postdoctoral training programs that prepare the next generation of researchers in biomedical informatics, data science, and artificial intelligence/machine learning (AI/ML). NLM emphasizes cutting-edge, forward-looking training experiences that equip trainees to address complex health and biomedical challenges through advanced computational approaches. Applications may propose the creation of new training programs or the renewal of existing NLM-supported programs. These programs are designed to meet the growing demand for researchers with deep expertise in biomedical computing, data science, and AI/ML, with clear relevance to health and biomedical research. Recognizing the inherently interdisciplinary nature of these fields, NLM seeks programs that integrate methods and perspectives across disciplines to advance biomedical informatics, data science, and AI/ML.

**Draft labels and reasons**

- `domain.ai` — Trains researchers specifically in AI/ML.
  Source passage: “artificial intelligence/machine learning”

- `theme.workforce` — Training the STEM research workforce is the main objective.
  Source passage: “predoctoral and postdoctoral training programs”

Scope decisions: Independent Clinical Trial Not Allowed is a prohibition, not evidence that the FOA funds clinical trials. Biomedical informatics is not automatically NLP or public health.

**Administrative text for context**

City or township governments
Small businesses
County governments
Nonprofits having a 501(c)(3) status with the IRS, other than institutions of higher education
Public and State controlled institutions of higher education
Native American tribal governments (Federally recognized)
Native American tribal organizations (other than Federally recognized tribal governments)
State governments
Others (see text field entitled "Additional Information on Eligibility" for clarification)
Special district governments
Independent school districts
Nonprofits that do not have a 501(c)(3) status with the IRS, other than institutions of higher education
Private institutions of higher education
Public housing authorities/Indian housing authorities
For profit organizations other than small businesses
Foreign Organizations/International CollaborationsNon-domestic (non-U.S.) Entities (Foreign Institutions) are not eligible to apply.Non-domestic (non-U.S.) components of U.S. Organizations are not eligible to apply.

## grants_357524: Accelerating Solutions to Improve Access and Quality of Empirically-Supported Practices for Youth Mental Health (R01 Clinical Trial Optional)

Source: https://www.grants.gov/search-results-detail/357524

Frozen input: `snapshots/grants_357524.json`

Split: `newly_selected`

**Program text for review**

This NOFO is a call to action in response to the mental health crisis in the United States. We seek applications that will study methods to increase access to evidence-based interventions and services for youth mental health, including those living in rural areas, inner cities, and other under-resourced areas, and youth experiencing housing and food insecurities and out-right homelessness. Applications should address research related to optimizing assessment, intervention and service strategies, overcoming challenges related to the workforce shortage, wait lists for treatment, integration of treatment and preventive interventions into settings where people are most likely to be best identified as needing care (eg: schools, social service, pediatric medicine and justice), and service interventions that address systemic barriers to access and quality of mental health care (structural, policy, organizational, value (cost/financing), management).

**Draft labels and reasons**

- `domain.mental_health` — Youth mental-health services are the primary problem.
  Source passage: “services for youth mental health”

- `population.children` — Youth are the target population.
  Source passage: “youth mental health”

- `population.rural` — Explicitly targets rural beneficiaries, even though the matcher lacks this exact synonym.
  Source passage: “those living in rural areas”

- `population.underserved` — Under-resourced and insecure-housing populations are substantive targets.
  Source passage: “other under-resourced areas”

- `theme.equity` — Removing systemic access barriers for underserved youth is a health-equity objective.
  Source passage: “systemic barriers to access and quality of mental health care”

- `method.clinical_trial` — Clinical trials are an explicitly permitted funded method.
  Source passage: “R01 Clinical Trial Optional”

Scope decisions: A provider workforce shortage does not itself make the FOA a STEM workforce-training grant.

**Administrative text for context**

Native American tribal organizations (other than Federally recognized tribal governments)
Nonprofits that do not have a 501(c)(3) status with the IRS, other than institutions of higher education
Public and State controlled institutions of higher education
Nonprofits having a 501(c)(3) status with the IRS, other than institutions of higher education
Independent school districts
Native American tribal governments (Federally recognized)
Public housing authorities/Indian housing authorities
City or township governments
County governments
State governments
Others (see text field entitled "Additional Information on Eligibility" for clarification)
Special district governments
Small businesses
Private institutions of higher education
For profit organizations other than small businesses
Other Eligible Applicants include the following:
Alaska Native and Native Hawaiian Serving Institutions; Asian American Native American Pacific Islander Serving Institutions (AANAPISISs); Eligible Agencies of the Federal Government; Faith-based or Community-based Organizations; Hispanic-serving Institutions; Historically Black Colleges and Universities (HBCUs); Indian/Native American Tribal Governments (Other than Federally Recognized); Non-domestic (non-U.S.) Entities (Foreign Organizations); Regional Organizations; Tribally Controlled Colleges and Universities (TCCUs) ; U.S. Territory or Possession; Non-domestic (non-U.S.) Entities (Foreign Organizations) are not eligible to apply.
Non-domestic (non-U.S.) components of U.S. Organizations are not eligible to apply.
Foreign components, as defined in the NIH Grants Policy Statement, are not allowed.

## grants_357434: Effectiveness Trials to Test Mental Health System Interventions (R61/R33 Clinical Trial Required)

Source: https://www.grants.gov/search-results-detail/357434

Frozen input: `snapshots/grants_357434.json`

Split: `newly_selected`

**Program text for review**

This R61/R33 concept complements NIMHs suite of clinical trial NOFOs by supporting feasibility and infrastructure development (R61) followed by well-powered clinical trials (R33) to test the effectiveness of system interventions and strategies for improving the organization, delivery, coordination, and clinical and functional outcomes of mental health services. System interventions - which may span, for example, structural, policy, organizational, and interpersonal domains - attend to issues about the access, equity, engagement/utilization, value (cost/financing), management, or quality and safety of mental health services, with the goal of improved care processes and clinical and functional outcomes. Accordingly, the focus of system interventions may include a variety of care settings, such as health systems and organizations, mental health and community clinics, schools, and child welfare or juvenile justice systems

**Draft labels and reasons**

- `domain.mental_health` — Mental-health service systems are the central topic.
  Source passage: “outcomes of mental health services”

- `method.clinical_trial` — Clinical trials are explicitly funded and required.
  Source passage: “well-powered clinical trials”

- `theme.equity` — Equity of access is an explicit system-intervention objective.
  Source passage: “access, equity, engagement/utilization”

Scope decisions: Schools and child-welfare systems appear as examples among settings; children are not a primary target population of this broadly scoped notice.

**Administrative text for context**

Native American tribal organizations (other than Federally recognized tribal governments)
For profit organizations other than small businesses
State governments
Independent school districts
City or township governments
Public and State controlled institutions of higher education
Nonprofits having a 501(c)(3) status with the IRS, other than institutions of higher education
Special district governments
Others (see text field entitled "Additional Information on Eligibility" for clarification)
County governments
Nonprofits that do not have a 501(c)(3) status with the IRS, other than institutions of higher education
Small businesses
Public housing authorities/Indian housing authorities
Private institutions of higher education
Native American tribal governments (Federally recognized)
Other Eligible Applicants include the following:
Alaska Native and Native Hawaiian Serving Institutions; Asian American Native American Pacific Islander Serving Institutions (AANAPISISs); Eligible Agencies of the Federal Government; Faith-based or Community-based Organizations; Hispanic-serving Institutions; Historically Black Colleges and Universities (HBCUs); Indian/Native American Tribal Governments (Other than Federally Recognized); Non-domestic (non-U.S.) Entities (Foreign Organizations); Regional Organizations; Tribally Controlled Colleges and Universities (TCCUs) ; U.S. Territory or Possession.

## grants_364202: FY27 Guidelines for Brownfield Cleanup Grants

Source: https://www.grants.gov/search-results-detail/364202

Frozen input: `snapshots/grants_364202.json`

Split: `newly_selected`

**Program text for review**

This notice announces the availability of funds and solicits applications from eligible entities to carry out cleanup activities at brownfield sites owned by the applicant. Eligible entities include government organizations, Federally recognized Tribes, and nonprofit organizations.
Please see Section 2.A. for the complete list of eligible entities. Applications must meet all threshold eligibility criteria in Section 2.B. and the 20% cost share requirement in Section 2.C. to be considered eligible to receive a Cleanup Grant. Refer to the FY27 Brownfields Frequently Asked Questions (FAQs) for additional information.
An applicant may only submit ONE Cleanup Grant application in the FY27 competition cycle. Applicants may request up to $500,000 to clean up one brownfield site or to allocate up to $500,000 among multiple sites.
An applicant may request funding to address hazardous substances and/or petroleum contamination at one or more brownfield sites. The applicant must be the sole owner of the site(s) that is the subject of its Cleanup Grant application and must own the site(s) by January 21, 2027, to be eligible to receive a Cleanup Grant. An applicant cannot propose an alternate site if a site identified in the application is determined by EPA to be ineligible for funding. EPA strongly recommends contacting the Regional Brownfields Contact listed in Section 1.E. to ensure the proposed site(s) is eligible for funding prior to submitting your application.
The Comprehensive Environmental Response, Compensation and Liability Act (CERCLA) requires applicants to provide a 20% cost share of the federal funds for Cleanup Grants. For example, a $500,000 Cleanup Grant awarded by EPA will require the recipient to provide a $100,000 cost share. The cost share, which may be in the form of a contribution of money, labor, material, or services, must be for eligible and allowable costs under the grant, as described in the grant regulations at 2 CFR § 200.306. See Section 2.C. for details.

**Draft labels and reasons**

- `domain.climate` — This falls under the environment half of the broad Climate and environment concept: remediation of hazardous/petroleum contamination.
  Source passage: “cleanup activities at brownfield sites”

Scope decisions: The label is environmental remediation, not a claim that the notice explicitly funds climate-change research. A service/cleanup grant can still have a substantive domain, just as the BJA service grant has mental health.

**Administrative text for context**

Others (see text field entitled "Additional Information on Eligibility" for clarification)
See Section 2 of the full announcement for eligibility details.

## grants_363268: Unlocking Dataset Value for AI-Enabled Scientific Discovery (AI Datasets)

Source: https://www.grants.gov/search-results-detail/363268

Frozen input: `snapshots/grants_363268.json`

Split: `previously_seen`

**Program text for review**

This program will advance scientific community datasets to enable scientific discovery and innovation using artificial intelligence (AI) and other methods. Its goal is to increase the value that can be derived from existing scientific datasets by leveraging novel methods and artificial intelligence (AI). This will unlock new AI-driven insights. It can enable interdisciplinary research. It also enables investigations outside of the original motivation for data collection and analysis.
The program seeks to 1) apply AI-based capabilities to feature extraction and metadata generation, and the integration of multiple datasets. 2) Develop robust data pipelines necessary for automated analysis of existing datasets and similar use-cases by AI tools and systems. 3) Augment and/or harmonize existing datasets to better enable use by AI data pipelines and automated analysis.
Proposals should address dataset security and integrity. Governance and the process for scientific communities to contribute to the datasets should also be addressed. Proposals are encouraged to leverage existing resources. These may include
NSF data platforms
, the
NSF Integrated Data Systems and Services program
, the
NSF-led National AI Research Resource
, the
Genesis Mission platform
, or other national infrastructure.
NSF is open to exploring partnerships with philanthropy, private industry, or the non-profit sector to support additional proposals or collaborative opportunities that will advance AI-driven scientific discovery through unlocking the value of high-impact scientific datasets.
Expanding Participation in STEM, NSF Priorities, and Gold Standard Science:
NSF prioritizes cutting-edge discovery science and engineering research, advancing technology and innovation, and creating opportunities for all Americans. NSF has established priorities set forth by Congress, the administration and the NSF director to promote
NSF's mission

**Draft labels and reasons**

- `domain.ai` — AI-based scientific dataset reuse is the primary objective.
  Source passage: “scientific discovery and innovation using artificial intelligence”

- `theme.community` — Community contribution and governance are substantive project-design requirements, rather than a generic invitation to collaborate.
  Source passage: “the process for scientific communities to contribute to the datasets”

Scope decisions: Do not infer open science solely from dataset use: this API synopsis does not explicitly require open access, FAIR data or data sharing. Dataset-security safeguards alone are not a cybersecurity research objective.

**Administrative text for context**

NSF priorities
and are encouraged to align their proposals with them, where appropriate. NSF also expects the highest standards of scientific rigor, integrity and adherence tenets of
Gold
Standard Science
in proposals, as appropriate for the field of science and research modality.
Others (see text field entitled "Additional Information on Eligibility" for clarification)
*Who May Submit Proposals: Proposals may only be submitted by the following:
-For-profit organizations: U.S.-based commercial organizations, including small businesses, with strong capabilities in scientific or engineering research or education and a passion for innovation.
-Non-profit, non-academic organizations: Independent museums, observatories, research laboratories, professional societies and similar organizations located in the U.S. that are directly associated with educational or research activities.
-Other Federal Agencies and Federally Funded Research and Development Centers (FFRDCs): Prospective proposers from other Federal Agencies and FFRDCs, including NSF sponsored FFRDCs, must follow the guidance in PAPPG Chapter I.E.2 regarding limitations on eligibility.
-State and Local Governments
-Institutions of Higher Education (IHEs): Two- and four-year IHEs (including community colleges) accredited in, and having a campus located in the US, acting on behalf of their faculty members. Special Instructions for International Branch Campuses of US IHEs: If the proposal includes funding to be provided to an international branch campus of a US institution of higher education (including through use of sub-awards and consultant arrangements), the proposer must explain the benefit(s) to the project of performance at the international branch campus, and justify why the project activities cannot be performed at the US campus.
-Tribal Nations: An American Indian or Alaska Native tribe, band, nation, pueblo, village, or community that the Secretary of the Interior acknowledges as a federally recognized tribe pursuant to the Federally Recognized Indian Tribe List Act of 1994, 25 U.S.C. §§ 5130-5131.

## grants_329325: Algebra and Number Theory

Source: https://www.grants.gov/search-results-detail/329325

Frozen input: `snapshots/grants_329325.json`

Split: `newly_selected`

**Program text for review**

The Algebra and Number Theory program supports research in algebra, algebraic and arithmetic geometry, number theory, and representation theory.
Conference proposals
The Algebra and Number Theory program also provides support for conferences, workshops, summer/winter schools, and similar activities. Proposals should be submitted to PD 20-1264 using the "Conference" proposal type in research.gov.

**Draft labels and reasons**

Gold draft: `[]` / abstain.

Scope decisions: Algebra, arithmetic geometry, number theory and representation theory are outside the ontology. Generic mathematical research and conferences are not STEM workforce development.

**Administrative text for context**

in May for events that will take place in January through April of the following year
in October for events that will take place in May through December of the following year.
In order to allow time for external review, proposals with budget requests exceeding $50,000 should be submitted nine to twelve months before the event is scheduled to take place.
Second Friday of October
Unrestricted (i.e., open to any type of entity above), subject to any clarification in text field entitled "Additional Information on Eligibility"

## grants_340544: Topology

Source: https://www.grants.gov/search-results-detail/340544

Frozen input: `snapshots/grants_340544.json`

Split: `newly_selected`

**Program text for review**

The Topology program supports research on algebraic topology, including chromatic, equivariant, motivic, and (un)stable homotopy, homology and cohomology theories; bordism and K-theory; topological manifolds; knots and links; geometric topology; differential topology; transformation groups; topological quantum field theories; contact and symplectic structures; infinity and model categories; and topological data analysis.
Conferences
Topology proposals for conferences, workshops, summer/winter schools, and similar activities must be submitted to PD 22-1267 using the "Conference" or “Travel” proposal type in research.gov.
The program’ssubmission windows for conference/travel proposalsare September 1-30 and April 1-30. Proposals with budgets not exceeding $50,000 should be submitted during a submission window that occursat least six months prior to the event. Proposals with budget requests that exceed $50,000 should be submitted during a submission window that occursat least eight months prior to the event.
Principal Investigators should carefully read the relevant sections of the PAPPG to obtain important information regarding the substance of such proposals and note the additional requirements for travel support requests for international events.

**Draft labels and reasons**

Gold draft: `[]` / abstain.

Scope decisions: Pure topology and its mathematical subfields are outside the ontology. Topological data analysis alone is not an explicit AI, NLP, causal or geospatial method.

**Administrative text for context**

Unrestricted (i.e., open to any type of entity above), subject to any clarification in text field entitled "Additional Information on Eligibility"

## grants_348985: Research Experiences for Undergraduates (REU)

Source: https://www.grants.gov/search-results-detail/348985

Frozen input: `snapshots/grants_348985.json`

Split: `newly_selected`

**Program text for review**

The Research Experiences for Undergraduates (REU) program supports active research participation by undergraduate students in any of the areas of research funded by the National Science Foundation. REU projects involve students in meaningful ways in ongoing research programs or in research projects specifically designed for the REU program. This solicitation features two mechanisms for supporting student research:
REU Sites
are based on independent proposals to initiate and conduct projects that engage a number of students in research. REU Sites may be based in a single discipline or academic department or may offer interdisciplinary or multi-department research opportunities with a coherent intellectual theme.
REU Supplements
may be included as a component of proposals for new or renewal NSF grants or cooperative agreements or may be requested for ongoing NSF-funded research projects.
REU projects with an international dimension are welcome.
Undergraduate student participants in either REU Sites or REU Supplements must be U.S. citizens, U.S. nationals, or U.S. permanent residents.
Students do not apply to NSF to participate in REU activities, and NSF does not select students for the opportunities. Investigators who receive REU awards establish their own process for receiving and reviewing applications and selecting students, and students follow the instructions provided by each REU Site or REU Supplement to apply. (In some cases, investigators pre-select students for REU Supplements.) To identify appropriate REU Sites, students should consult the directory of active REU Sites on the Web at
https://www.nsf.gov/crssprgm/reu/reu_search.cfm
.

**Draft labels and reasons**

- `theme.workforce` — Providing undergraduates with research training is the primary STEM workforce-development objective.
  Source passage: “active research participation by undergraduate students”

Scope decisions: Undergraduates are not equivalent to children. The API synopsis does not identify a target underserved population or research domain.

**Administrative text for context**

Others (see text field entitled "Additional Information on Eligibility" for clarification)
*Who May Serve as PI:
For REU Site proposals, a single individual may&nbsp;be designated as the Principal Investigator. This individual will be responsible for overseeing all aspects of the award. However, one additional person may be designated as Co-Principal Investigator if developing and operating the REU Site would involve such shared responsibility.&nbsp;After a proposal is awarded,&nbsp;some NSF units may allow the addition of more Co-PIs if an exceptional case can be made for why the management of the REU Site must be distributed.
