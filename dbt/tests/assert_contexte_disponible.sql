-- Warn (not fail) when a budget year has no World Bank context yet: the dashboard
-- then shows current-Ariary figures only for that year.
{{ config(severity='warn') }}

select annee, version_texte
from {{ ref('dim_annee') }}
where not coalesce(contexte_complet, false)
