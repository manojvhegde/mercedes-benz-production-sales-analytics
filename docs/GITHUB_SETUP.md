# GitHub setup and faculty review

## Suggested repository details

- **Repository name:** `mercedes-benz-production-sales-analytics`
- **Description:** `Global Mercedes-Benz Cars production and reported sales analytics (FY2022–FY2025), with Python, Streamlit dashboard, datasets and validation.`
- **Suggested topics:** `data-analytics`, `python`, `streamlit`, `automotive`, `time-series-analysis`, `data-visualization`, `mercedes-benz`

## Create the repository

1. Sign in to GitHub and choose **New repository**.
2. Set the name and description above.
3. Choose **Public** if the course/faculty permit public academic code and source-derived data. A public repo is easier for evaluators to access and for Streamlit Community Cloud deployment. Choose **Private** if your faculty or institution requires restricted access.
4. Because this project already contains its own README, `.gitignore` and license, create an empty repository. Do not pre-create another README, `.gitignore` or license during repository creation.
5. Create the repository.

## Upload the project through the website

1. Extract the downloaded project ZIP on a computer. Do not upload the ZIP itself as the repository contents.
2. Open the new, empty repository.
3. Select **Add file → Upload files**.
4. Drag the contents of the extracted project folder (including hidden files such as `.gitignore` and the `.github` folder) into the upload area. Do not drag the outer folder if it would create an unwanted extra folder level.
5. Check that `README.md`, `app.py`, `data/`, `src/`, `scripts/`, `tests/`, `outputs/`, `book_chapter/` and `deliverables/` appear at the repository root.
6. Use the commit message `Add Mercedes-Benz production and sales analytics project` and commit to `main`.

GitHub's browser uploader currently supports up to 100 files per upload and limits each browser-uploaded file to 25 MiB. This package is arranged to fit within those limits. If the browser upload fails, use GitHub Desktop or Git from a computer instead.

## Invite the mentor as a collaborator

1. Open the repository and go to **Settings**.
2. Under **Access**, choose **Collaborators** (the label may be shown as **Collaborators and teams** in some layouts).
3. Select **Add people**.
4. Search for the mentor's GitHub username, or use the email address supplied by the mentor if GitHub offers it as a match.
5. Select the correct account and send the invitation.
6. Ask the mentor to accept the GitHub invitation. The access page should show the invitation as accepted rather than pending.

For a personal repository, collaborators can read and push changes. If the mentor only needs to review the public repository, they can already view it without collaborator access; the requested collaborator invitation is still a separate step.

## Deploy the dashboard

1. Sign in to Streamlit Community Cloud using GitHub.
2. Choose **Create app** and select the existing repository.
3. Select branch `main` and the main file path `app.py`.
4. Deploy. Streamlit reads package dependencies from `requirements.txt`.
5. When deployment succeeds, copy the generated `https://<app-name>.streamlit.app` URL into the README's Dashboard section and send it to the faculty reviewer.

For private repositories, Streamlit Community Cloud needs additional GitHub access. The account deploying the app must have admin permissions to the repository. Consult the official Streamlit documentation linked below.

## Final review before sharing

- Open the README and check the repository structure is visible at the root.
- Open each CSV and confirm it is present under `data/`.
- Open `app.py`, `requirements.txt` and `src/analytics.py` on GitHub.
- Open the PPTX/PDF under `deliverables/presentation/` and the chapter under `book_chapter/`.
- Confirm the GitHub Actions workflow completes successfully.
- Confirm the mentor invitation has been accepted.
- Add the deployed dashboard URL to the README after deployment.

## Official help

- Create a repository: https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository
- Upload files: https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository
- Invite collaborators: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository
- Streamlit deployment: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
