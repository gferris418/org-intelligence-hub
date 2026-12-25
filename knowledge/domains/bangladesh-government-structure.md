# Domain Pack: Bangladesh Government Structure

Pack ID: `bd-government-structure` · Status: starter notes (hierarchy overview). Facts below are drawn from official and secondary sources as of late 2026; treat political leadership as time-bounded.

## This is one pluggable domain pack among many

The core of this repository (policies, skills, templates, schema) is **domain-neutral**. Country-, sector-, and domain-specific knowledge lives in modular packs under `knowledge/domains/`. This pack provides a hierarchical overview of the Government of Bangladesh for use in opportunity identification, buyer resolution, and context loading.

Dimensions of this pack: `country_code: BD` · domain: government; related subject areas: public administration and procurement (descriptive) · `own_company_ids`: not yet assigned (applicable to OWN-BD-* companies).

## Provenance

- Sources: Cabinet Division Rules of Business listings, e-procure Department Tree, official government portals, and reputable secondary reporting (as of 2026-12-25).
- Tiers: structure of ministries/divisions is `verified` (Rules of Business / official portals); current political leadership is `reported` (news/gazette) and subject to change.
- `captured_at`: 2026-12-25
- Prefer official sources for updates. Record `effective_date` for leadership changes.

## Hierarchical overview

### Top level
- **President** (Head of State)
  - President’s Office
    - Public Division
    - Personal Division

- **Prime Minister** (Head of Government)
  - Prime Minister’s Office
  - Cabinet Division
  - Armed Forces Division
  - Ministry of Defence (often held by the PM)

### Ministries, divisions, and key subordinate bodies

1. **Ministry of Agriculture**
   - Department of Agricultural Extension (DAE)
   - Bangladesh Agricultural Development Corporation (BADC)

2. **Ministry of Civil Aviation and Tourism**
   - Civil Aviation Authority of Bangladesh (CAAB)

3. **Ministry of Commerce**
   - Export Promotion Bureau
   - Trading Corporation of Bangladesh (TCB)

4. **Ministry of Cultural Affairs**
   - Department of Archaeology

5. **Ministry of Defence**
   - Armed Forces Division
   - Service headquarters and defence agencies

6. **Ministry of Disaster Management and Relief**
   - Department of Disaster Management

7. **Ministry of Education**
   - Secondary and Higher Education Division
   - Technical and Madrasah Education Division

8. **Ministry of Environment, Forest and Climate Change**
   - Department of Environment
   - Forest Department

9. **Ministry of Expatriates’ Welfare and Overseas Employment**
   - Bureau of Manpower, Employment and Training (BMET)
   - Wage Earners’ Welfare Board

10. **Ministry of Finance**
    - Finance Division
    - Economic Relations Division (ERD)
    - Internal Resources Division (National Board of Revenue)
    - Financial Institutions Division
    - Bangladesh Bank (autonomous)

11. **Ministry of Fisheries and Livestock**
    - Department of Fisheries
    - Department of Livestock Services

12. **Ministry of Food**
    - Directorate General of Food

13. **Ministry of Foreign Affairs**
    - Political / Multilateral / Bilateral wings

14. **Ministry of Health and Family Welfare**
    - Health Services Division
    - Medical Education and Family Welfare Division
    - Directorate General of Health Services (DGHS)

15. **Ministry of Home Affairs**
    - Public Security Division
    - Security Services Division
    - Bangladesh Police, Border Guard Bangladesh (BGB), Rapid Action Battalion (RAB)

16. **Ministry of Housing and Public Works**
    - Public Works Department (PWD)
    - Urban development authorities (e.g., RAJUK)

17. **Ministry of Industries**
    - Bangladesh Investment Development Authority (BIDA)
    - Bangladesh Standards and Testing Institution (BSTI)
    - BSCIC, BCIC

18. **Ministry of Information and Broadcasting**
    - Department of Films and Publications
    - Bangladesh Betar, Bangladesh Television

19. **Ministry of Labour and Employment**
    - Department of Labour

20. **Ministry of Land**
    - Land Administration, Land Records and Surveys
    - Land Appeal Board

21. **Ministry of Law, Justice and Parliamentary Affairs**
    - Legislative and Parliamentary Affairs Division
    - Law and Justice Division

22. **Ministry of Liberation War Affairs**
    - Jatiya Muktijoddha Council (JAMUKA)

23. **Ministry of Local Government, Rural Development and Co-operatives**
    - Local Government Division
    - Rural Development and Co-operatives Division
    - LGED, city corporations, municipalities, Union Parishads

24. **Ministry of Planning**
    - Bangladesh Planning Commission
    - Implementation Monitoring and Evaluation Division (IMED)

25. **Ministry of Posts, Telecommunications and Information Technology**
    - ICT Division
    - Posts and Telecommunications Division
    - Bangladesh Computer Council, BTRC

26. **Ministry of Primary and Mass Education**
    - Directorate of Primary Education
    - Bureau of Non-Formal Education

27. **Ministry of Public Administration**
    - Civil service and field administration (Division / District / Upazila)

28. **Ministry of Power, Energy and Mineral Resources**
    - Power Division
    - Energy and Mineral Resources Division
    - Power Development Board, Petrobangla

29. **Ministry of Railways**
    - Bangladesh Railway

30. **Ministry of Religious Affairs**
    - Islamic Foundation
    - Hindu, Buddhist and Christian Welfare Trusts

31. **Ministry of Road Transport and Bridges**
    - Road Transport and Highways Division
    - Bridges Division
    - Roads and Highways Department (RHD)

32. **Ministry of Science and Technology**
    - Atomic Energy Commission

33. **Ministry of Shipping**
    - Bangladesh Inland Water Transport Authority (BIWTA)
    - Port authorities

34. **Ministry of Social Welfare**
    - Department of Social Services

35. **Ministry of Textiles and Jute**
    - Department of Textiles

36. **Ministry of Water Resources**
    - Bangladesh Water Development Board (BWDB)
    - Water Resources Planning Organization (WARPO)

37. **Ministry of Women and Children Affairs**
    - Department of Women Affairs

38. **Ministry of Youth and Sports**
    - Department of Youth Development
    - National Sports Council

39. **Ministry of Chittagong Hill Tracts Affairs**

### Constitutional / independent bodies
- Bangladesh Parliament Secretariat
- Election Commission Secretariat
- Anti-Corruption Commission (ACC)
- Bangladesh Public Service Commission (BPSC)
- Supreme Court and subordinate judiciary


## Canonical buyer IDs (registry)

The following `ENT-BUY-BD-*` entries have been proposed in `registry/buyers.yaml` (status: candidate (unverified), source: Rules of Business / e-procure as of 2026-12-25). Resolve names to these IDs. Full list includes the original 6 seeded buyers plus the ministries and key units below.

| ID | Name | Unit |
|----|------|------|
| ENT-BUY-BD-MOA | Ministry of Agriculture | ministry |
| ENT-BUY-BD-MOA-DAE | Department of Agricultural Extension | department |
| ENT-BUY-BD-MOF | Ministry of Finance | ministry |
| ENT-BUY-BD-MOF-FD | Finance Division | division |
| ENT-BUY-BD-MOHFW | Ministry of Health and Family Welfare | ministry |
| ENT-BUY-BD-MOHFW-DGHS | Directorate General of Health Services | department |
| ENT-BUY-BD-MOPA | Ministry of Public Administration | ministry |
| ENT-BUY-BD-MOP | Ministry of Planning | ministry |
| ENT-BUY-BD-MOE | Ministry of Education | ministry |
| ENT-BUY-BD-MOPEMR | Ministry of Power, Energy and Mineral Resources | ministry |
| ENT-BUY-BD-MOLGRDC | Ministry of Local Government, Rural Development and Co-operatives | ministry |
| ENT-BUY-BD-MOLGRDC-LGED | Local Government Engineering Department | department |
| ENT-BUY-BD-MOI | Ministry of Industries | ministry |
| ENT-BUY-BD-MOC | Ministry of Commerce | ministry |
| ENT-BUY-BD-MOFA | Ministry of Foreign Affairs | ministry |
| ENT-BUY-BD-MOEFCC | Ministry of Environment, Forest and Climate Change | ministry |
| ENT-BUY-BD-MOWR | Ministry of Water Resources | ministry |
| ENT-BUY-BD-MOWR-BWDB | Bangladesh Water Development Board | department |
| ENT-BUY-BD-MORTB | Ministry of Road Transport and Bridges | ministry |
| ENT-BUY-BD-MORTB-RHD | Roads and Highways Department | department |
| ENT-BUY-BD-MOR | Ministry of Railways | ministry |
| ENT-BUY-BD-MOPTIT | Ministry of Posts, Telecommunications and Information Technology | ministry |
| ENT-BUY-BD-MOPTIT-ICT | ICT Division | division |
| ENT-BUY-BD-MOYS | Ministry of Youth and Sports | ministry |
| ENT-BUY-BD-MOWCA | Ministry of Women and Children Affairs | ministry |
| ENT-BUY-BD-MOSW | Ministry of Social Welfare | ministry |
| ENT-BUY-BD-MOLWA | Ministry of Liberation War Affairs | ministry |
| ENT-BUY-BD-MOLJPA | Ministry of Law, Justice and Parliamentary Affairs | ministry |
| ENT-BUY-BD-MOL | Ministry of Land | ministry |
| ENT-BUY-BD-MOLE | Ministry of Labour and Employment | ministry |
| ENT-BUY-BD-MOEWOE | Ministry of Expatriates’ Welfare and Overseas Employment | ministry |
| ENT-BUY-BD-MOCHTA | Ministry of Chittagong Hill Tracts Affairs | ministry |
| ENT-BUY-BD-MOPME | Ministry of Primary and Mass Education | ministry |
| ENT-BUY-BD-MOIB | Ministry of Information and Broadcasting | ministry |
| ENT-BUY-BD-MOCA | Ministry of Cultural Affairs | ministry |
| ENT-BUY-BD-MORA | Ministry of Religious Affairs | ministry |
| ENT-BUY-BD-MOST | Ministry of Science and Technology | ministry |
| ENT-BUY-BD-MOFAL | Ministry of Fisheries and Livestock | ministry |
| ENT-BUY-BD-MOFOOD | Ministry of Food | ministry |
| ENT-BUY-BD-MODMR | Ministry of Disaster Management and Relief | ministry |
| ENT-BUY-BD-MOCAT | Ministry of Civil Aviation and Tourism | ministry |
| ENT-BUY-BD-MOTJ | Ministry of Textiles and Jute | ministry |
| ENT-BUY-BD-MOHPW | Ministry of Housing and Public Works | ministry |
| ENT-BUY-BD-MOHPW-PWD | Public Works Department | department |

(Original seeded: ENT-BUY-BD-NAVY, ENT-BUY-BD-BCG, ENT-BUY-BD-MOS, ENT-BUY-BD-MOD, ENT-BUY-BD-MHA, ENT-BUY-BD-DGDP.)

All proposed entries carry `status: proposed`, `verified_at: null`, and source_of_record pointing to Rules of Business / e-procure (2026-12-25). Leadership is not stored; update effective_date when gazetted.

## Notes for use
- Resolve buyer names to canonical `ENT-BUY-BD-*` IDs when they exist (see existing maritime pack and registry).
- Propose new registry entries for additional ministries/agencies via pull request; do not invent IDs.
- Leadership (ministers) is time-bounded; update with `effective_date` when gazetted changes occur.
- Production Neon writes remain disabled; this pack lives in Git (source of truth for knowledge packs).

## Open questions
- Which additional agencies should receive canonical `ENT-BUY-*` entries for opportunity tracking?
- Official subscription sources for procurement notices across ministries?
