-- One row per year covered by a finance law, with its economic context.
-- Real terms: amounts are expressed in Ariary of the latest year with a published CPI
-- (coefficient = CPI of that year / CPI of the year). Years without CPI get no coefficient.
with budget_annees as (
    select distinct annee, version_texte from {{ ref('int_depenses_institutions') }}
),

contexte as (
    select * from {{ ref('stg_wb__contexte') }}
),

reference as (
    select annee as annee_reference, ipc_base_2010 as ipc_reference
    from contexte
    where ipc_base_2010 is not null
    qualify row_number() over (order by annee desc) = 1
)

select
    b.annee,
    b.version_texte,
    c.pib_courant_ariary,
    c.population,
    c.ipc_base_2010,
    c.inflation_pct,
    c.deflateur_pib,
    c.taux_change_mga_usd,
    r.annee_reference                                      as annee_prix_constants,
    safe_divide(r.ipc_reference, c.ipc_base_2010)          as coef_prix_constants,
    c.ipc_base_2010 is not null and c.pib_courant_ariary is not null
        and c.population is not null                       as contexte_complet,
    c.date_extraction                                      as date_extraction_banque_mondiale
from budget_annees as b
left join contexte as c using (annee)
cross join reference as r
