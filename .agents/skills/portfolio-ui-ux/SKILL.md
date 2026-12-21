---
name: portfolio-ui-ux
description: Apply project-specific DESIGN.md and UI/UX Pro Max principles to new or changed interfaces, components, visual reviews, interaction, responsive layout and accessibility. Skip non-visual work.
---

# Portfolio UI/UX workflow

1. Read root `DESIGN.md`, existing brand guidelines, token files, applicable project skills, and current implementation before proposing visual changes. Owner-approved assets, stack, brand and security constraints take precedence. Do not copy proprietary interfaces, assets or distinctive brand layouts.
2. Classify the product, audience, device and critical task. Establish clear hierarchy, typography, spacing, reusable tokens and components. For new design, choose original options; use the Awesome DESIGN.md collection to study general principles, not transplant competitor branding.
3. Consult [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) for domain and stack-specific guidance. If the reviewed upstream skill is already available locally, run its documented Python search from its skill folder: `python3 scripts/search.py "<product type> <industry> <keywords>" --design-system -p "<project name>"`. Query relevant UX and stack guidance as needed. Treat outputs as proposals; reconcile conflicts with DESIGN.md. If missing, use this local workflow and report that upstream search was not run. Do not install or execute unreviewed third-party code.
4. Implement with existing components and platform-native APIs; avoid new dependencies unless approved. Account for initial/loading/empty/error/success/offline states where applicable, disabled and pending actions, valid forms, and reduced motion. Use meaningful content and rights-cleared assets. Never fabricate operational data or progress.
5. Verify the affected journey at desktop/mobile or relevant native device sizes, keyboard/focus order, accessible names, contrast (WCAG AA where applicable), touch targets, text scaling, screen-reader semantics, and relevant interactions. Verify build/tests and document evidence; do not claim unrun checks. For sensitive flows use synthetic data, preserve authorization/privacy and disclose blockers.
6. Update DESIGN.md only when a design decision is accepted; update existing project progress/README according to repository rules. Use reviewable branches and do not merge or deploy without owner approval. No new GitHub Actions.

## Reviewed upstream references

- [UI/UX Pro Max instructions at reviewed revision](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/435d25c34b0667df8b62fd31f18866adf9fd948a/src/ui-ux-pro-max/SKILL.md). Optional external source, not vendored or automatically installed.
- [Awesome DESIGN.md](https://github.com/VoltAgent/awesome-design-md): reference catalog for documenting design decisions. Use general design principles only; do not import a third-party brand or imitate an existing proprietary interface.
- This local skill is original, self-contained agent guidance. It does not bundle the upstream searchable datasets, scripts, or third-party DESIGN.md files.

## New projects

Copy this skill and the starter DESIGN.md structure into a new repository, add the AGENTS.md trigger, replace sample direction with the actual approved product direction, and link DESIGN.md in the README. Use the existing stack and document unresolved choices rather than inventing tokens.

## Third design pillar: Taste Skill

Read [portfolio-taste](../portfolio-taste/SKILL.md) for frontend art direction, responsive visual critique and interface copy (including copy-only work). Use it with UI/UX Pro Max for research and DESIGN.md as the brand authority. Follow existing product-specific guidance first. The local adaptation does not require the external kit.
