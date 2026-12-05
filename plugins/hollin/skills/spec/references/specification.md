# Specification workflow

Use the shared specification role and procedure under
`../../build/references/roles/specification.md` and
`../../build/references/procedures/specification.md`.

Standalone spec work does not change workflow state. When build invokes it, the
root coordinator validates `spec.md` or `clarifications.md` before committing
the relevant transition.
