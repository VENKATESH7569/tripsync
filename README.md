# TripSync

![Status: alpha](https://img.shields.io/badge/status-alpha-205782)

Collect group preferences through a shared form, then build a day-by-day route that respects everyone's hard constraints.

![The synthetic group itinerary with its local route schematic](docs/demo.png)

## The problem

A group itinerary is not an average vote: a dietary need, a no-go or a driving limit should not disappear because another traveller prefers a busy day. TripSync flags impossible combinations explicitly.

## Features

Separate organiser and invitation links, persistent preferences under nicknames, exact route search on up to seven candidate stops and seven days, overnight bases, driving times, food checks, booking checklist, a local route schematic, cent-exact cost splits and PDF/ICS exports. Optional OSRM routing and model-assisted stop suggestions never override the constraints.

## Quickstart

```sh
git clone https://github.com/bhav1212/tripsync.git
cd tripsync
uv run --locked streamlit run app.py
```

With [uv](https://docs.astral.sh/uv/) installed, open <http://127.0.0.1:8501> and click **Run example**. To try the shared flow, select **Create a shared trip**, copy both links, submit preferences in a second browser tab using the invitation, then open the organiser link and build the plan.

## Configuration and privacy

The local example uses an explicitly illustrative Lake Constance catalogue, not current prices, opening times or restaurant guarantees. Edit [`config/lake.json`](config/lake.json), including the driving-minute matrix in place order, or point `TRIP_CATALOG` at your own. The exact search maximizes visits, balances the days, then minimizes driving; it implements the strictest pace and driving cap, union of must-sees/no-gos and all required food options. Tickets are per person, lodging per group/night, and meals or fuel are not included unless entered as shared cost.

Loopback-only by default. To share remotely, run your own access-controlled HTTPS deployment and set `TRIP_PUBLIC_URL` to its reachable origin. A localhost link cannot reach friends on another device. Invite links permit submissions; the separate organiser link is a bearer secret. Keep it private. SQLite data in `WORK_HOME` is not encrypted. This alpha is for small trusted groups, not anonymous public hosting.

Set `OSRM_ORIGIN` only to a routing service you operate or may use; enabling it sends catalogue coordinates to its `/table/v1/driving` endpoint. There is no public demo-server dependency, tile service or live traffic promise. For optional model suggestions, launch `uv run --extra model streamlit run app.py` and use local Ollama (`llama3.2`). Other LiteLLM `TRIP_MODEL` values require provider credentials, `TRIP_ALLOW_HOSTED=true` and UI consent. Only manually entered suggestion text is sent; costs may apply.

## Architecture

```mermaid
flowchart LR
  Invite[Traveller form] --> Store[(Local preferences)]
  Store --> Solver[Exact constrained planner]
  Catalogue --> Solver
  OSRM -->|optional durations| Solver
  Solver --> Book[Map, bases, costs, PDF and ICS]
```

## Roadmap

Editable submissions via per-member links, expense-by-payer reconciliation and richer opening-hour constraints. The schematic is not turn-by-turn navigation.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Use fictitious trips and nicknames in examples.

## License

[MIT](LICENSE).
