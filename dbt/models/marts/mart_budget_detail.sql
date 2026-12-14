-- Dashboard table (long format) for stacked charts: one row per year x institution x nature,
-- with French display labels. Opérations d'ordre excluded.
select
    f.annee,
    f.version_texte,
    f.secteur,
    i.institution_nom,
    f.categorie,
    f.financement,
    case f.nature
        when 'solde'          then 'Salaires (solde)'
        when 'indemnites'     then 'Indemnités'
        when 'biens_services' then 'Biens et services'
        when 'transferts'     then 'Transferts et subventions'
        when 'invest_interne' then 'Investissement (financement interne)'
        when 'invest_externe' then 'Investissement (financement externe)'
    end                                                     as nature_libelle,
    f.montant_ariary
from {{ ref('fct_budget') }} as f
inner join {{ ref('dim_institution') }} as i using (institution_id)
where not f.is_operation_ordre
