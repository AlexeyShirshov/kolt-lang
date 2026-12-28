# Working on the documentation

The public site uses DocFX with a checked-in tool manifest. From the repository root, install the .NET 10 SDK (selected by global.json) and a runtime supported by the pinned DocFX tool (CI installs .NET 8 and 9 alongside .NET 10). Then:

```sh
dotnet tool restore
dotnet docfx build docs/docfx.json --warningsAsErrors
dotnet docfx serve docs/_site
```

Open the local address printed by DocFX. Do not commit generated docs/_site files.

## Structure

- getting-started: installation and first program.
- language: draft Kolt language specification, proposals, and design decisions.
- guide: tutorials, including ownership.
- reference: current language and SDK behavior.
- engine: readable compiler overview.
- project: contribution instructions.
- ru: Russian-language articles.
- kolt: project vision, design principles, architecture decisions, and development notes.
- user: detailed guides for the inherited Kotlin/CLR compiler and SDK.
- specs: repository-only catalog with separate sections for shared compiler contracts, Kolt design, and inherited Kotlin/CLR contracts. The legacy section also links to the original DotKt documentation. Schema files live in `specs/compiler/ir`; update their consumers when moving them.

The public site uses an explicit content allowlist and excludes `project/internal`.
Keep the navigation in toc.yml and both course editions synchronized.

## Writing tutorials

Introduce motivation first, then define the terms, explain the mechanism, compare concrete C# and Go examples and their limits, and finally show hypothetical Kolt examples and a self-check. Label pseudocode and unimplemented features. Do not require prior knowledge of another ownership language. Prefer small, precise examples; link to canonical specifications instead of reproducing them. Distinguish value semantics, access permissions, resource obligations and physical storage.

## Publishing

The Docs workflow builds pull-request previews and publishes main-branch documentation to GitHub Pages after a successful build. The repository owner must select GitHub Actions as the Pages source if it is not enabled. Pull requests never deploy the public site.

### Use concrete technical language

Name the value, variable, function or resource involved. Say which operation is allowed or rejected and why (for example, reading a file after close or returning a buffer twice). Avoid abstract language about rights, authority and responsibility without identifying the operation and its compiler-visible effect. Define a term using a familiar concrete case before relying on it. Do not use circular definitions, unnecessary metaphors or filler. In both editions, prefer direct developer-to-developer explanations.

### Use the present tense for language rules

Explain the design model directly: write “the compiler checks” or “the compiler rejects”, not “the compiler would check” or “the compiler should reject”. State the implementation status at the course entrance and label design-model examples. Distinguish the rules of the described model from genuinely unresolved design decisions and measured behavior of a released compiler. Do not present planned functionality as shipped.
