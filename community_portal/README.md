# Science in Service community portal

Local prototype for fictional test data only. Run from the project root with Python 3.9+ and SQLite 3.24+ using the standard library.

    python3 -m community_portal init
    python3 -m community_portal serve

The first command privately prompts for the single editor username and password. Run it once. The second starts the development server on http://127.0.0.1:8765/ until Ctrl+C. Open that exact address. Use separate browser profiles for different accounts. No default credentials exist. Run tests with `python3 -m unittest community_portal.test_portal -v`.

## Editorial process

1. Anyone can send a general question after consent. The editor screens the original. Discard it or enter a new de-identified version for the contributor board. The application clears the original database field in either case. This is not secure erasure of database pages or backups.
2. Applicants choose usernames and describe their affiliation. Verify their identity and credentials independently, including control of the requested username. Assign one role in Applications and access. A role change invalidates existing sessions. There is no email verification, recovery or automated license check.
3. Approved users can submit full text and references for a question or independent work. Save drafts elsewhere first. The portal has no attachment storage, autosave or private messaging. Authors sign in to see status and feedback.
4. The editor can return, reject or route the immutable submission. A pharmacist and clinical provider must independently approve every version. Question-linked work always requires a third Islamic guidance review. For independent work the author or editor can require it. The editor should always enable this for religious content. Guidance must be in the submitted text. Reviewers request changes when guidance needs revision. Their review notes remain private except revision requests shared with the author.
5. Enter the previous submission ID to revise your latest returned, withdrawn or published version in the same format and topic. A revision requires fresh approvals and replaces the published ancestor only at publication. Reviewers cannot sign their own work or sign twice under different roles with the same account. Check for duplicate identities manually. Historical sign-offs persist when accounts change roles. Withdraw affected publications and reject pending work if prior sign-offs become unreliable.
6. Only the editor can publish a ready submission or withdraw it. Publication displays the screened question, full work, references and review roles with dates on this portal. Check for personal information and permissions before publishing. Names and feedback stay private. The audit table records workflow actions and access changes.

## Before public use

The static build does not include this portal. Store the ignored .community-data directory outside any public web root. Never serve the project root or publish the database. Use fictional data for local testing.

A public launch needs a separate HTTPS application host, production server, secure cookies and origin configuration, hardened authentication with recovery and reviewer MFA, abuse controls, private persistent storage with tested backups, and a policy for privacy, access, retention and removal. Review these controls before collecting real questions. The current server binds to loopback and accepts only its exact local host. Do not expose it through a tunnel. Link the static site only after deployment and end-to-end testing.

The serve command creates the revisions table for existing local databases. The editor verifies board certification for clinical reviewers and completed religious training for scholars independently. These checks are manual. Only the editor and verified reviewers may download blank templates from community_portal/packets. Use simple filenames with letters, digits, underscores or hyphens and .pdf or .docx. No packet templates are bundled. Static public drafts do not inherit portal approvals.
