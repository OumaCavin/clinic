# Architecture

Every diagram in this folder is stored as a pure Mermaid `.mmd` file, without
Markdown wrappers, code fences or headers. GitHub renders that format
natively, and the same files can be dropped into any Mermaid compatible
tool.

| Diagram | File | What it shows |
| --- | --- | --- |
| System architecture | [system-architecture.mmd](diagrams/system-architecture.mmd) | The browser, the platform edge, the application process and the data layer |
| Request and data flow | [request-data-flow.mmd](diagrams/request-data-flow.mmd) | A full page request and a form submission through the Django stack |
| Deployment pipeline | [ci-cd-pipeline.mmd](diagrams/ci-cd-pipeline.mmd) | GitHub Actions, the checks and the two hosting targets |
| Data model | [data-model.mmd](diagrams/data-model.mmd) | The entity relationships and the fields of every model |
| Django components | [django-components.mmd](diagrams/django-components.mmd) | How the project package, the app, the templates and the assets fit together |
| Patient journey | [patient-journey.mmd](diagrams/patient-journey.mmd) | The path from finding the clinic to a confirmed appointment |
| Project structure | [project-structure.mmd](diagrams/project-structure.mmd) | The directory layout, converted from the original text tree |
| Security layers | [security-layers.mmd](diagrams/security-layers.mmd) | The edge, application, data and operational safeguards |
| Deployment topology | [deployment-topology.mmd](diagrams/deployment-topology.mmd) | The build stage, the runtime stage and the platform services |

## Rendering the diagrams

The diagrams can be rendered in the browser with the Mermaid live editor at
[mermaid.live](https://mermaid.live), by pasting the contents of any `.mmd`
file. They are also embedded in the [README](../README.md) so they render in
the repository page.

## Design decisions

**The application is rendered on the server.** Every page is a Django template
and every form posts back to Django. The JavaScript only improves the
experience, it never decides whether a request is valid. That keeps the site
working without JavaScript and makes the data path auditable.

**Requests and appointments are separate.** A public booking request is not an
appointment. The request is stored in `AppointmentRequest`, and staff turn it
into a real `Appointment` with a `Patient` record once the patient has been
contacted. That avoids creating duplicate or incomplete patient records from
half filled web forms.

**Configuration comes from the environment.** The same settings module runs on
a laptop and on Railway or Render. Every environment specific value has a
documented variable, and the local variant of each block is kept as a comment
directly underneath so a local run can be restored by uncommenting it.

**Uploads belong in object storage.** Railway and Render have an ephemeral
filesystem, so the media directory is treated as a development convenience
only. The deployment path moves uploads to an S3 compatible bucket.

**Static files are hashed and compressed.** WhiteNoise serves them from the
application process, which removes the need for a separate CDN service on the
free tier while still giving long lived cache headers.
