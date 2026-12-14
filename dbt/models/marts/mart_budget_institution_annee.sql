-- Dashboard-ready table (Looker Studio): one row per year x institution, real spending only.
-- "Opérations d'ordre" are accounting entries, not spending: excluded here, kept in fct_budget.
with budget as (
    select * from {{ ref('fct_budget') }}
    where not is_operation_ordre
),

par_institution as (
    select
        annee,
        institution_id,
        any_value(version_texte)                                                    as version_texte,
        any_value(secteur)                                                          as secteur,
        sum(if(nature = 'solde', montant_ariary, 0))                                as solde,
        sum(if(categorie = 'fonctionnement' and nature != 'solde', montant_ariary, 0)) as fonctionnement_hors_solde,
        sum(if(nature = 'invest_interne', montant_ariary, 0))                       as investissement_interne,
        sum(if(nature = 'invest_externe', montant_ariary, 0))                       as investissement_externe,
        sum(if(categorie = 'investissement', montant_ariary, 0))                    as investissement,
        sum(montant_ariary)                                                         as total
    from budget
    group by annee, institution_id
)

select
    p.annee,
    p.institution_id,
    i.institution_nom,
    p.secteur,
    i.type_institution,
    p.version_texte,
    p.solde,
    p.fonctionnement_hors_solde,
    p.solde + p.fonctionnement_hors_solde                                      as fonctionnement,
    p.investissement_interne,
    p.investissement_externe,
    p.investissement,
    p.total,
    safe_divide(p.total, sum(p.total) over (partition by p.annee))             as part_budget_annee,
    safe_divide(p.investissement_externe, nullif(p.investissement, 0))         as part_invest_externe,
    -- Context columns are additive within a year, so Looker can sum them by sector.
    a.annee_prix_constants,
    p.total * a.coef_prix_constants                                            as total_prix_constants,
    safe_divide(p.total, a.population)                                         as total_par_habitant,
    safe_divide(p.total * a.coef_prix_constants, a.population)                 as total_par_habitant_prix_constants,
    safe_divide(p.total, a.pib_courant_ariary)                                 as part_pib
from par_institution as p
inner join {{ ref('dim_institution') }} as i using (institution_id)
left join {{ ref('dim_annee') }} as a using (annee)
