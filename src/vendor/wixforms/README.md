The form state machine and REST adapters in this folder come from Wix's published Headless Templates skill (forms and shared/rest), read on 2026-12-15:
https://www.wix.com/skills/headless-templates/forms/INSTRUCTIONS.md

The forms and submissions REST adapters have their import paths adjusted to this local folder. config.ts contains the public visitor client ID, not an administrator credential. src/enquiry.ts owns the presentation; validation and submission remain in the shipped store.
