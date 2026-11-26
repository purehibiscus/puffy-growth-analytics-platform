select *
from {{ ref('fct_ga4_sequential_funnel_sessions') }}
where user_id is null
   or session_id is null