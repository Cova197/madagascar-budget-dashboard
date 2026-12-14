-- One row per year x institution label x spending nature, cleaned and in Ariary.
with source as (
    select * from {{ source('lfi_raw', 'lfi_depenses_institutions') }}
)

select
    annee,
    upper(trim(institution))                       as libelle_source,
    section,
    section = 'operations_ordre'                   as is_operation_ordre,
    nature,
    case nature
        when 'solde'          then 'fonctionnement'
        when 'indemnites'     then 'fonctionnement'
        when 'biens_services' then 'fonctionnement'
        when 'transferts'     then 'fonctionnement'
        else 'investissement'
    end                                            as categorie,
    case nature
        when 'invest_externe' then 'externe'
        when 'invest_interne' then 'interne'
        else 'interne'
    end                                            as financement,
    montant_milliers_ariary,
    montant_milliers_ariary * 1000                 as montant_ariary,
    fichier_source,
    page                                           as page_source
from source
