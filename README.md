# VisionAI Pro – AI Smart Attendance & Computer Vision Platform
 
AI-based smart attendance system with **Face Recognition** and **Face Liveness Detection**, built on **Amazon Rekognition** and deployed on AWS EC2.
 
> Primary use case: students prove they are physically present (Liveness), are identified by face (Rekognition Collection), and attendance is recorded automatically (DynamoDB).
> Bonus modules: facial analysis, face comparison, celebrity recognition, label detection, OCR and PPE detection.
 
---
 
## Table of Contents
 
1. [Features](#features)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Modules](#modules)
6. [Prerequisites](#prerequisites)
7. [AWS Setup](#aws-setup)
8. [Local / Server Setup](#local--server-setup)
9. [Running the Application](#running-the-application)
10. [Nginx, Route 53 and HTTPS](#nginx-route-53-and-https)
11. [How Attendance Works](#how-attendance-works)
12. [Security Notes](#security-notes)
13. [Troubleshooting](#troubleshooting)
14. [Clean Up](#clean-up)
15. [Optional DevOps Layer](#optional-devops-layer)
16. [Resume Summary](#resume-summary)
17. [Interview Explanation](#interview-explanation)
---
 
## Features
 
- Student enrollment with reference face image (`IndexFaces`)
- Face Liveness verification through the Amplify React component
- Face search and identification (`SearchFacesByImage`) with confidence thresholds
- Automatic attendance records (student, date, time, liveness confidence, face similarity, status)
- Duplicate-attendance prevention
- Attendance dashboard and reports
- Extra AI modules: DetectFaces, CompareFaces, RecognizeCelebrities, DetectLabels, DetectText, DetectProtectiveEquipment
---
 
## Architecture
 
![VisionAI Pro Architecture Diagram](architecture.png)
 
*Figure: End-to-end architecture – clients, React/Flask layers, Cognito, Rekognition, DynamoDB and the EC2/Nginx infrastructure.*
 
### Request flow (text view)
 
```
                         INTERNET
                            │
                     Route 53 (DNS)
                            │
                    Nginx (HTTPS / TLS)
              ┌─────────────┼───────────────┐
              │             │               │
        /  (Flask)    /api/ (Flask)   /liveverify/ (React + Vite)
              │             │               │
              └──────┬──────┘               │
                     │                      │
                  Boto3              Amplify FaceLivenessDetector
                     │                      │
        ┌────────────┼─────────────┐   Cognito Identity Pool
        ▼            ▼             ▼   (temporary credentials)
 Rekognition     DynamoDB      Rekognition
 Face Collection  Students +   Face Liveness
                  Attendance
```
 
### Attendance workflow
 
```
Student Registration
   → Upload face → IndexFaces → Rekognition Collection (FaceId)
   → Student metadata + FaceId → DynamoDB (VisionAI-Students)
 
Attendance
   → LiveVerify (Face Liveness) → Real person?
        No  → Reject
        Yes → Liveness reference image → SearchFacesByImage
            → ExternalImageId = student_id → DynamoDB lookup
            → Attendance record (VisionAI-Attendance) → Dashboard
```
 
---
 
## Tech Stack
 
| Layer                      | Technology                              |
| -------------------------- | --------------------------------------- |
| AI / Computer Vision       | Amazon Rekognition                      |
| Face Liveness              | Amazon Rekognition Face Liveness        |
| Face Database              | Rekognition Face Collection             |
| Backend                    | Python 3.12, Flask                      |
| AWS SDK                    | Boto3 / Botocore                        |
| Frontend                   | HTML5, CSS3, JavaScript                 |
| Liveness Frontend          | React + Vite                            |
| AWS UI Integration         | AWS Amplify UI React Liveness           |
| Authentication/Credentials | Amazon Cognito Identity Pool            |
| Database                   | Amazon DynamoDB                         |
| Compute                    | Amazon EC2 (Ubuntu 24.04 LTS)           |
| Reverse Proxy              | Nginx                                   |
| DNS                        | Amazon Route 53                         |
| Security                   | IAM Roles & Policies                    |
| Web Security               | HTTPS / TLS (Let's Encrypt / Certbot)   |
 
---
 
## Project Structure
 
```
smart-vision/
├── app.py                      # Flask application (all modules + APIs)
├── requirements.txt
├── .env                        # (optional) local configuration, never commit
│
├── templates/
│   ├── index.html              # Dashboard
│   ├── facial_analysis.html
│   ├── face_comparison.html
│   ├── celebrity_recognition.html
│   ├── label_detection.html
│   ├── text_detection.html
│   ├── ppe_detection.html
│   ├── student_register.html
│   └── smart_presence.html
│
├── static/
│   └── style.css
│
├── architecture.png            # Architecture diagram used in README
└── liveness-ui/                # React + Vite Face Liveness frontend
    ├── .env                    # VITE_API_BASE_URL, VITE_COGNITO_IDENTITY_POOL_ID
    ├── vite.config.js
    └── src/App.jsx
```
 
---
 
## Modules
 
| #  | Module                | Brand name         | Rekognition API                  |
| -- | --------------------- | ------------------ | -------------------------------- |
| 1  | Facial Analysis       | Facial Intelligence| `DetectFaces`                    |
| 2  | Face Comparison       | Identity Match     | `CompareFaces`                   |
| 3  | Celebrity Recognition | Star Finder        | `RecognizeCelebrities`           |
| 4  | Label Detection       | Visual Discovery   | `DetectLabels`                   |
| 5  | Text Detection (OCR)  | Vision OCR         | `DetectText`                     |
| 6  | PPE Detection         | Safety Vision      | `DetectProtectiveEquipment`      |
| 7  | Face Liveness         | LiveVerify         | `CreateFaceLivenessSession`, `GetFaceLivenessSessionResults` |
| 8  | Student Registration  | SmartPresence      | `IndexFaces` + DynamoDB          |
| 9  | Smart Attendance      | SmartPresence      | Liveness + `SearchFacesByImage`  |
| 10 | Attendance Dashboard  | SmartPresence      | DynamoDB reports                 |
 
Modules 1–6 accept JPG/JPEG/PNG images up to 10 MB, keep a Base64 preview visible after submit, and render results server-side with Jinja.
 
---
 
## Prerequisites
 
- AWS account with access to Rekognition, DynamoDB, Cognito, EC2, Route 53
- EC2 instance: Ubuntu Server 24.04 LTS, 8 GB RAM, 50 GB storage, IAM role attached
- A registered domain name (HTTPS is required for browser camera access)
- Region used throughout: **ap-south-1 (Mumbai)**. Keep Rekognition, DynamoDB and Cognito in the same region.
---
 
## AWS Setup
 
### 1. Rekognition face collection
 
```bash
aws rekognition create-collection \
  --collection-id smart-vision-students \
  --region ap-south-1
```
 
### 2. DynamoDB tables
 
| Table                | Partition key              |
| -------------------- | -------------------------- |
| `VisionAI-Students`  | `student_id` (String)      |
| `VisionAI-Attendance`| `attendance_id` (String)   |
 
### 3. Cognito Identity Pool (for Face Liveness)
 
Cognito → Identity pools → Create → **Guest access** → create new role `VisionAI-Liveness-UnauthRole` → pool name `VisionAI-Liveness-IdentityPool` → basic (classic) flow → Create.
 
Copy the **Identity Pool ID** (format `ap-south-1:xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`).
 
Grant the guest role permission to start liveness sessions (see [Security Notes](#security-notes) for least privilege).
 
### 4. IAM
 
- EC2 instance role: permissions for Rekognition, DynamoDB (and S3 if used).
- Cognito unauthenticated role: `rekognition:StartFaceLivenessSession`.
---
 
## Local / Server Setup
 
### System packages
 
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv curl unzip tree
```
 
### AWS CLI
 
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
aws configure set region ap-south-1
```
 
### Python environment
 
```bash
mkdir smart-vision && cd smart-vision
python3 -m venv venv
source venv/bin/activate
 
pip install --upgrade pip
pip install Flask boto3 botocore python-dotenv Pillow flask-cors
pip install --upgrade boto3 botocore      # needed for Face Liveness APIs
pip freeze > requirements.txt
```
 
### Verify AWS connectivity
 
```python
import boto3
sts = boto3.client("sts", region_name="ap-south-1")
print(sts.get_caller_identity()["Arn"])
```
 
Verify the Rekognition collection:
 
```bash
aws rekognition describe-collection --collection-id smart-vision-students --region ap-south-1
```
 
Verify Boto3 supports Face Liveness (both should print `True`):
 
```python
import boto3
r = boto3.client("rekognition", region_name="ap-south-1")
print(hasattr(r, "create_face_liveness_session"))
print(hasattr(r, "get_face_liveness_session_results"))
```
 
### React liveness UI
 
```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt install -y nodejs
 
cd smart-vision
mkdir liveness-ui && cd liveness-ui
npm create vite@latest . -- --template react
npm install
npm install @aws-amplify/ui-react @aws-amplify/ui-react-liveness aws-amplify
```
 
Create `liveness-ui/.env`:
 
```env
VITE_API_BASE_URL=https://your-domain.example
VITE_COGNITO_IDENTITY_POOL_ID=ap-south-1:xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```
 
`liveness-ui/vite.config.js`:
 
```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
 
export default defineConfig({
  plugins: [react()],
  base: '/liveverify/',
  server: {
    host: '0.0.0.0',
    port: 5173,
    allowedHosts: ['your-domain.example']
  }
})
```
 
---
 
## Running the Application
 
Open two terminals.
 
**Terminal 1 – Flask**
 
```bash
cd ~/smart-vision
source venv/bin/activate
python app.py          # http://<ec2-ip>:5000
```
 
**Terminal 2 – React liveness UI**
 
```bash
cd ~/smart-vision/liveness-ui
npm run dev -- --host 0.0.0.0 --port 5173
```
 
Restart both processes after any change to `app.py`, `.env` or `vite.config.js`.
 
> Port already in use?
> `ss -lntp | grep 5173` then `kill <PID>`
 
Build order used in this project: dashboard → Modules 1–6 → Liveness → Student registration → SmartPresence → attendance linked with liveness.
 
---
 
## Nginx, Route 53 and HTTPS
 
Browsers only allow camera access over HTTPS, so the app is served behind Nginx.
 
### 1. Route 53
 
Create an **A record** pointing your domain to the EC2 public IP.
 
### 2. Nginx
 
```bash
sudo apt install -y nginx
sudo vi /etc/nginx/sites-available/visionai
```
 
```nginx
server {
    listen 80;
    listen [::]:80;
    server_name your-domain.example;
 
    location /liveverify/ {
        proxy_pass http://127.0.0.1:5173;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
 
    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
 
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
 
```bash
sudo ln -s /etc/nginx/sites-available/visionai /etc/nginx/sites-enabled/visionai
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```
 
URL layout:
 
| URL                  | Served by             |
| -------------------- | --------------------- |
| `/`                  | Flask dashboard       |
| `/api/`              | Flask APIs            |
| `/liveverify/`       | React / Vite          |
 
### 3. HTTPS with Certbot (Let's Encrypt)
 
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.example
```
 
Certbot edits the Nginx config and adds the 80 → 443 redirect. Make sure the `ssl_certificate` paths in your 443 server block use **your own domain's** folder under `/etc/letsencrypt/live/`, then:
 
```bash
sudo nginx -t && sudo systemctl reload nginx
```
 
Update `liveness-ui/.env` to use the `https://` domain and restart the React process.
 
---
 
## How Attendance Works
 
1. **Register student** – Admin enters Student ID and name, uploads a clear front-facing photo.
   Flask calls `IndexFaces` with `ExternalImageId = student_id`; the returned `FaceId` and student metadata are stored in `VisionAI-Students`.
2. **Start attendance** – Student opens LiveVerify (`/liveverify/`) and completes the Face Liveness challenge.
3. **Liveness result** – Backend calls `GetFaceLivenessSessionResults` and checks the liveness confidence.
4. **Face search** – If liveness passes, the reference image from the session is searched with `SearchFacesByImage` against `smart-vision-students`.
5. **Identify** – `ExternalImageId` of the best match maps to the student in DynamoDB.
6. **Record** – An attendance item is written to `VisionAI-Attendance` (student, date, time, liveness confidence, face similarity, status). If the student already has attendance today, no duplicate is created.
7. **Report** – Dashboard shows Total / Present / Absent / Attendance %.
If the live face does not match the registered photo, **no attendance is marked**.
 
---
 
## Security Notes
 
- **Use least privilege.** During development the roles may have been given admin permissions. Before any real use:
  - Cognito guest role: only `rekognition:StartFaceLivenessSession`.
  - EC2 role: only the required `rekognition:*` actions on your collection, and `dynamodb:PutItem/GetItem/Scan/Query/UpdateItem` on the two tables.
- Do not commit `.env` files, Identity Pool IDs tied to production, or AWS keys.
- Prefer the EC2 IAM role over long-lived access keys.
- Do not run Flask with `debug=True` in production; use Gunicorn behind Nginx and run both services under systemd.
- Restrict EC2 security group: allow 80/443 publicly; allow 22 only from your IP; do not expose 5000/5173 once Nginx is set up.
- Face matching is probabilistic. Keep a high similarity threshold (e.g. 90%+) and do not treat a score as absolute proof of identity.
- Get consent before enrolling anyone's face, and follow applicable biometric/privacy regulations.
- Collections store face feature vectors, not the original images.
---
 
## Troubleshooting
 
| Problem                                   | Fix                                                                                          |
| ----------------------------------------- | -------------------------------------------------------------------------------------------- |
| `AccessDenied` from Rekognition/DynamoDB  | Check the EC2 instance role / Cognito guest role policies                                    |
| Camera does not open                      | Page must be served over HTTPS                                                               |
| Liveness UI blank at `/liveverify/`       | Confirm `base: '/liveverify/'` in `vite.config.js` and the domain in `allowedHosts`          |
| CORS errors                               | Install `flask-cors` and enable it in `app.py`                                               |
| `create_face_liveness_session` missing    | `pip install --upgrade boto3 botocore`                                                       |
| Port 5173 / 5000 already in use           | `ss -lntp \| grep <port>` then `kill <PID>`                                                  |
| Nginx 502 Bad Gateway                     | Flask or Vite process not running                                                            |
| `InvalidParameterException` on compare    | Use clear, front-facing photos containing a face                                             |
| Changes not visible                       | Restart `python app.py` and the React dev server                                             |
| Certificate path errors                   | Use the correct `/etc/letsencrypt/live/<your-domain>/` directory                             |
 
---
 
## Clean Up
 
To avoid ongoing charges, remove resources when finished:
 
```bash
aws rekognition delete-collection \
  --collection-id smart-vision-students \
  --region ap-south-1
```
 
Also delete the DynamoDB tables, Cognito Identity Pool, Route 53 record and stop/terminate the EC2 instance.
 
---
 
## Optional DevOps Layer
 
```
GitHub → Jenkins → Docker → Amazon ECR → EC2 → Docker Container → CloudWatch
 
Terraform → AWS Infrastructure
```
 
---
 
## Resume Summary
 
**VisionAI Pro – AI Smart Attendance System** | AWS Rekognition, Python, Flask, React, DynamoDB
 
- Developed an AI-powered Smart Attendance platform using Amazon Rekognition Face Recognition and Face Liveness to verify student identity and real human presence.
- Automated the Liveness → Face Search → Student Identification → Attendance workflow using Rekognition collections and DynamoDB.
- Implemented student enrollment with `IndexFaces` and identity matching with `SearchFacesByImage`, using confidence thresholds for recognition.
- Built additional AI vision modules for facial analysis, face comparison, celebrity recognition, object/label detection, OCR and PPE detection.
- Built and deployed using Python, Flask, Boto3, React/Vite, Cognito, DynamoDB, EC2, Nginx, Route 53, IAM and HTTPS.
---
 
## Interview Explanation
 
VisionAI Pro is an AWS-based computer vision platform whose primary use case is AI-powered student attendance.
 
During enrollment, the administrator enters student details and uploads a reference face image. The Flask backend uses Amazon Rekognition `IndexFaces` to store the facial representation in a Rekognition collection, while student metadata and the generated Face ID are stored in DynamoDB.
 
During attendance, the student completes Amazon Rekognition Face Liveness through a React-based camera interface. Once liveness succeeds, the backend obtains the liveness reference image and searches the registered collection using `SearchFacesByImage`.
 
The matched `ExternalImageId` maps the detected face to the student ID in DynamoDB. The system then retrieves the student details and automatically creates an attendance record containing the student, date, time, liveness confidence, face similarity and attendance status.
 
The platform also provides facial analysis, face comparison, celebrity recognition, label detection, text detection and PPE detection. It is hosted on AWS EC2 behind Nginx with Route 53 DNS and HTTPS.
 
### Key concepts demonstrated
 
- **AI/ML:** computer vision, face collections, similarity matching, confidence thresholds, liveness, OCR, object detection, facial attributes, PPE analysis
- **Backend:** Flask routing, REST APIs, multipart uploads, image validation, Base64 previews, exception handling, Boto3, DynamoDB
- **Frontend:** HTML/CSS dashboards, React components, Vite, browser camera integration, async API calls, live verification states
- **AWS:** Rekognition, DynamoDB, Cognito, EC2, IAM, Route 53, temporary credentials, HTTPS
- **Security:** IAM-based authorization, temporary Cognito credentials, HTTPS camera access, liveness checks, recognition thresholds, duplicate-attendance prevention
---
 
## Author
 
**Vikas Jagtap**
 
