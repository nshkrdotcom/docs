# Configuration and entry points

**The product has zero operator-set environment variables.** From a clean terminal, the default build produces the Jarvis-enabled Nook desktop. Installation creates a fresh, disarmed profile. Subsequent starts use the installed settings. The build, test suite, tray, optional-service setup and documentation all follow this contract.

## What the developer and owner actually do

These are entry points to implement in the existing scripts. Today the checked-in Nook build script builds the native binary. P0 expands it to assemble the paired desktop release.

| Task | Target entry point | Who supplies the inputs |
|---|---|---|
| Build the product | In the Nook checkout, `.\build.ps1` | The driver locates the two checkouts, verifies the recorded pairing, stages Jarvis and builds the native binary and desktop release. |
| Build the standalone generic provider | `.\build.ps1 -Variant Generic` | An explicit optional build argument selects the generic desktop. It needs only the Nook checkout. |
| Test a feature | Run mix test in its owning project, or pass the affected test file or line | ExUnit runs only fast async cases by default. Optional external checks require an explicit filter and justification in the test. |
| Work on Jarvis alone | From the Jarvis root, `mix setup --locked`, `mix test`, `mix quality --release` | The workspace owns its dependencies and locks. Tests allocate synthetic profiles and pass their options directly. |
| Install and start | `.\scripts\install.ps1`, then open Menu Nook from its installed shortcut | Install the verified build from the standard output directory. The first-run UI creates the profile, generates local secrets and offers source enrollment. Subsequent launches use the same shortcut. |
| Change sources, model or service | Use the paired console's settings | Select the actual source or installed model. Nook probes and saves the selection. The owner explicitly grants access and arms capture. |

A missing compiler, signed artifact, checkout or selected external service gets a specific diagnostic. The driver handles conventional tool discovery. A custom checkout location is an optional command argument such as `-JarvisPath`; the default is the sibling Jarvis checkout. The checkout supplies source for staging. The signed release manifest identifies the actual source revisions and content digests. The operator does not type revisions or paths on each build.

## Elixir configuration boundaries

| Layer | Source of truth | Consumer |
|---|---|---|
| Build graph | Checked-in desktop `mix.exs`, pair descriptor, locks and the named build target | Desktop Mix project during dependency resolution. |
| Shared application defaults | Desktop `config/config.exs` with `import Config`; `config_env()` for test-specific defaults where needed | Nook configures its Phoenix endpoint, PubSub and other application-wide defaults. |
| Values needed at VM boot | Desktop `config/runtime.exs` for genuine boot-time values, such as a fresh endpoint signing secret | Mix or the release evaluates this at boot. Keep it independent of Mix APIs, profile discovery and source enrollment. |
| Machine and profile settings | Nook-owned, versioned profile manifest created by the installer/first-run flow under the current user's protected application directory | ProfileOwner resolves the installation and profile, loads the file once and validates the closed manifest fields and types before starting private children. |
| Instance and worker options | A validated per-instance config value, adapter handles and explicit constructor arguments | The desktop passes them to `Jarvis.child_spec(opts)`, the named Repo/Oban pair, workers and source adapters. Tests supply different values for separate instances in the same VM. |
| Credentials and grants | Host-protected credential references and scoped SQLite grants respectively | The host resolves a credential only at its use boundary. Jarvis checks current grants for every sensitive operation. |

Elixir's application environment is an OTP configuration store. `Application.fetch_env!/2` reads that store. `System.fetch_env!/1` reads the OS process environment. Use the former at the owning Nook application boundary when a required application setting is appropriate. Keep profile-specific values out of global application configuration. Elixir recommends explicit options for libraries because application configuration is global and a dependency's own config files are not evaluated for its consumer.

The documented Elixir convention for a deployment that genuinely needs an OS-provided value is to read and validate it in the owning application's `config/runtime.exs` at boot. This design needs **zero such inputs**. No `.env` file, environment override precedence, per-option reader or exported token appears in the operator workflow. `Application.compile_env/3` is for values needed by compiled code. Ports, credentials, source grants, paths, models and capture settings are runtime data.

## Build selection with the existing desktop Mix project

The build driver creates an isolated staging tree preserving Nook's relative path to `sdk/provider`. It stages the verified Jarvis package, including its core code and `priv`, at `examples/desktop/vendor/jarvis` **inside the build tree**. The desktop Mix dependency reads the fixed path. The generic build uses the same desktop Mix project and omits the Jarvis dependency group. Require a supported target and fail explicitly on a typo. The relevant part of the target Mix file is:

```elixir
defp jarvis_deps do
  case Mix.target() do
    :host -> [{:jarvis, path: "vendor/jarvis"} | private_desktop_deps()]
    :generic -> []
    target -> Mix.raise("Unsupported desktop target #{inspect(target)}")
  end
end
```

`private_desktop_deps/0` returns the checked-in enabled-only dependencies. The default Mix target is `:host`. The build driver selects production for its Mix process and selects `:generic` only for the named generic build. Standard `MIX_ENV` and `MIX_TARGET` may be supplied privately to that child by the driver. The driver owns the values, isolates build outputs, and discards them at exit. No product-specific environment variable selects a path, a Git checkout, an application mode or a runtime feature. CI calls the same driver. Fail on a missing package or digest mismatch rather than producing a generic release under the product name.

## Replace environmental configuration at its source

| Current location | Required implementation |
|---|---|
| Desktop `mix.exs` and the paired-build scripts | Delete the environment-selected Jarvis path/ref branches and install the single staged dependency rule above. Release variants are fixed at build time. |
| Desktop `config/runtime.exs`, `lib/nook_desktop.ex`, and the standalone status example | Set the dashboard loopback port default to 47291 and use the existing provider defaults 43127 (desktop) or 43128 (status). Derive endpoint URL, listener and origin check from one effective port. Generate the per-boot endpoint secret. The host provisions and passes the provider credential explicitly. A port conflict reports the occupied endpoint. Tests inject fixture ports. Remove the environment-selected project/demo bridge and automatic model/review flags. |
| `lib/jarvis_host.ex`, `jarvis_config.ex`, scanner and source modules | Resolve the current user's application-data directory via the native Windows known-folder API. Use the paired installation manifest to resolve signed tools. Load profile, routes, capabilities and limits through ProfileOwner. Pass typed options to children. Scanner requests a fixed native Git operation. The native launcher constructs a restricted child environment centrally for Git/tool isolation. |
| Jarvis root driver, live consumer and both repositories’ tests | Keep product build inputs explicit. Delete the qualification and workload drivers. ExUnit owns per-test directories, instance handles and fake adapters. A selected live case accepts only resources owned by its fixture. |
| Native launcher, installer, release templates and optional services | Resolve toolchain/OS paths with the platform tooling. The launcher owns fixed VM settings. When a pinned upstream process requires its own environment-based configuration, its installer or launcher supplies it only to that child from validated settings and protected credentials. This includes the optional Hindsight deployment. Installing or using the base product requires no Hindsight settings. |

Do not implement a new generic settings framework. Nook gets one boot assembly point. Per-profile changes go through the owner settings flow, which validates, persists and revises config before opening affected capabilities. New grants require their own authorized command. Jarvis accepts all instance-specific configuration in its child options and ordinary calls.

## Acceptance for configuration changes

Use fast injected-options tests for runtime behavior. Actual release assembly, OS install and reboot below concern packaging or installation only and are outside plain mix test and routine CI. Each exceptional automated case uses an explicit live or slow tag and states the concrete behavior being qualified.

1. From a fresh shell and sibling checkouts, run the product build and generic build through their named commands. Inspect release contents and confirm the intended package set for each. Use the packaging commands only when verifying packaging. The default test path performs no release build. Check build composition when changing packaging, with no product-specific environment entries or dotenv file.
2. Install into a fresh Windows user profile, start from the shortcut, enroll a synthetic source, restart Windows and start again from the shortcut. Verify persisted settings, disarmed restart and exact build identity. A missing optional service disables its own capability.
3. For an explicitly selected packaging check, launch the build as a child with deliberately invalid obsolete selector values scoped to that child. Product build, startup and configuration must produce the same result. Scan the owned Elixir project files, config, library modules, examples and tests for OS environment reads/writes, including `System` and `:os` calls. Check startup arguments at the single configuration boundary and prohibit ambient per-profile lookups.
4. Start two test instances in one VM with different profiles, routes and limits. Each must retain its own values without changing process environment or global application config. A malformed current profile reports its validation error. An unrecognized file is rejected before writing.

## Owner settings for long-running operation

Expose the independent metadata budget and maintenance reserve, current occupancy and forecast in the existing profile settings/status. In the validated `limits` map use positive integer `metadata_bytes` and `maintenance_reserve_bytes` (reserve excluded from routine allocation), and bounded positive `clock_jump_tolerance_us` (default 120000000). Require a measured/proposed finite budget and verified reserve before durable arming; the empty disarmed bootstrap does not authorize unlimited storage. Validate the totals against local disk pressure and hard product maxima. Keep source payload limits separate from metadata, managed backup and engine volumes. A persistent restrictive retention change, including unpinning, uses the existing maintenance approval and independent guard rather than an ordinary unrestricted setting write. Ordinary expiry does not rotate that token. The host owns validated UTC sampling and the clock-discontinuity tolerance (initially 120 seconds); a maintenance-only native confirmation flow previews due closure if a trusted anchor cannot be established. Keep the affected expiry-sensitive views unavailable while uncertain. A deliberate reimport action names an ordinarily expired source occurrence or a bounded uncertain restore selection and shows the proposed holding period; an automatic reconciliation cannot silently perform it. After restore show which historical intervals require deliberate reimport or a verified forward boundary.
