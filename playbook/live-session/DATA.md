# DATA (filled on site by `loader`; empty template)

## Source
- Interface: <!-- API base URL / MCP server / MotherDuck db -->
- Docs: <!-- link -->
- Attached as: <!-- e.g. ATTACH 'md:bakery' AS org (READ_ONLY) -->

## Tables (organizer)
| table | grain | rows | key columns | notes |
|---|---|---|---|---|

## Views (ours, analysts query these, not raw tables)
| view | grain | definition summary |
|---|---|---|
| v_pnl_daily | location × day | |
| v_item_margin | item (× location) | |
| v_demand_hourly | item × location × weekday × hour | |
| v_labor_shift | location × shift | |
| v_baseline | scope × period | counterfactual forecast |

## Actions available
| action | params | cost | reversible | tier |
|---|---|---|---|---|

## Glossary / gotchas
-
