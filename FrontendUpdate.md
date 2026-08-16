DDAS Frontend – Development Update

Current Status

The DDAS frontend prototype has been developed using React and is currently running with mock data.

The frontend covers the main user flow, authentication, role-based access, dataset browsing, duplicate alert flow, user activity and admin monitoring.

The frontend is currently prepared for integration with the FastAPI backend.

Tech Stack

• React.js
• JavaScript
• CSS
• React Router DOM
• Vite
• Fetch API
• Mock data for current development

The project does not use TypeScript, Tailwind, Bootstrap, Material UI, Redux, Axios, Firebase or Next.js.

Frontend Structure

The main folders are:

src/assets – images and other static assets

src/components – reusable UI components

src/components/auth – authentication-related components

src/components/common – Navbar, Header, Sidebar, Footer and other common components

src/components/datasets – reusable dataset components such as DatasetCard

src/context – global application state, mainly authentication and current user information

src/data – mock users, datasets, downloads and alerts used during frontend development

src/pages/auth – Login and Signup pages

src/pages/dashboard – Dashboard pages

src/pages/datasets – Datasets, Dataset Details, My Downloads and Alerts pages

src/routes – application routing and protected routes

src/services – API communication layer

src/styles – global styling

Main Pages

Authentication:

Login handles user login, email validation, password validation, authentication errors and role-based access.

Signup handles account creation, email validation, strong password requirements, password confirmation and validation errors. New accounts are assigned the USER role by default.

Regular User Pages:

Dashboard – Shows personal statistics and recent user activity.

Datasets – Allows users to search and browse available datasets and view their basic metadata.

Dataset Details – Shows detailed dataset information and provides the download flow.

My Downloads – Shows only the download history of the currently logged-in user.

My Alerts – Shows only alerts belonging to the currently logged-in user.

Admin Pages:

Admin Dashboard – Shows institutional-level statistics and monitoring information.

Admin functionality includes dataset management, user management, download activity, system-wide duplication alerts and storage/bandwidth information.

Regular users should not have access to admin-only information or controls.

Authentication and Role Separation

The frontend currently supports two roles:

ADMIN

USER

The authenticated user's role determines which dashboard, navigation options and data they can access.

ADMIN users can access system-level and institutional information.

USER users can access normal dataset functionality and only their own downloads and alerts.

Users cannot select the ADMIN role during signup. New registrations automatically receive the USER role.

Actual authentication security and authorization will eventually be enforced by the FastAPI backend.

Current Demo Accounts

ADMIN

Email: [admin@ddas.in](mailto:admin@ddas.in)
Password: Admin@12345

USER

Email: [user@ddas.in](mailto:user@ddas.in)
Password: User@12345

These credentials are only for frontend development/testing and can be changed later.

DDAS Main Flow

The basic DDAS flow is:

User selects a dataset → Opens dataset details → Requests download → Duplicate check is performed → Result is returned → User is alerted if an existing copy is found.

If a duplicate exists, the user can view the existing copy information and either use the existing copy or choose to download anyway.

If no duplicate is found, the user can proceed with the download.

The frontend only displays the duplicate-check result. Actual duplicate detection, checksum generation, file comparison and database checking will be handled by the backend.

Data Handling

Mock data is currently being used for frontend development.

The frontend separates institutional/system-level data from user-specific data.

Every newly registered user should start with:

0 downloads
0 alerts
0 duplicate downloads prevented
0 storage saved
Empty personal history

A newly registered user must not inherit the download or alert history of an existing user.

Backend Integration

The main API communication layer is located in:

src/services/api.js

This layer will eventually communicate with the FastAPI backend.

The backend will handle authentication, password hashing, authorization, user management, database operations, dataset storage, checksum generation, duplicate detection, download management and alerts.

The frontend should mainly handle UI, user interaction, client-side validation and communication with the backend APIs.

Important UI Decisions

Technical implementation details should not be unnecessarily exposed to regular users.

This includes checksums, internal dataset IDs, database IDs and other backend-specific information.

Regular users should mainly see useful information such as:

Dataset name
File size
Time period
Spatial domain
Source
Existing copy location
Existing copy timestamp
Duplicate status

Current Design

The current design uses:

Background: #F7F7F3
Primary: #234E5A
Sage: #6F8F72
Gold: #C49A5A
Text: #263238
Cards: #FFFFFF
Borders: #D9D8D0

The objective is to maintain a clean, professional and institutional/research-oriented interface.

The frontend is designed to be responsive across desktop, tablet and mobile devices.

Current Development Status

Completed:

• Frontend project structure
• Login and Signup
• Authentication flow
• Password validation
• Role-based UI
• User Dashboard
• Admin Dashboard
• Dataset browsing
• Dataset Details
• Download flow
• Duplicate alert interface
• My Downloads
• My Alerts
• Mock data
• Responsive layout
• Design system

Pending:

• FastAPI integration
• Real database
• Real authentication
• Backend authorization
• Password hashing
• Real duplicate detection
• Real checksum comparison
• Actual dataset storage
• Production deployment

Important for Team Integration

The frontend should be treated as the UI and interaction layer.

When the backend is connected, the existing mock API/data logic should be replaced with actual FastAPI API calls while keeping the current pages and components wherever possible.

Frontend and backend responsibilities should remain separate.

Password hashing, checksum generation, actual duplicate detection and real authorization should not be implemented in the frontend.

Running the Frontend

From the ddas-frontend folder:

npm install

npm run dev

The local development URL will be provided by Vite.

Team Development

The frontend is currently maintained separately so that frontend development does not directly affect the stable main branch.

Future changes should preferably be made through separate feature branches, tested properly and then merged into the frontend branch/main branch as required.
