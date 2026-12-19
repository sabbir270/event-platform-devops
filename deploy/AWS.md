# Deploying to AWS EC2 (free tier)

> Cost warning: stay inside the AWS Free Tier. Set up a **billing alarm** (Billing → Budgets → "Zero spend budget")
> before you start, and **stop or terminate the instance** when you no longer need it.

## 1. Launch the server
1. AWS Console → EC2 → **Launch instance**
2. Name `event-platform`, image **Ubuntu Server 24.04 LTS**, type **t2.micro / t3.micro** (free-tier eligible)
3. Create a key pair (`.pem` file) and keep it safe
4. Security group: allow **SSH (22) from My IP only**, **HTTP (80)** and **HTTPS (443)** from anywhere
5. Launch, then copy the **Public IPv4 address**

## 2. Prepare the server
```bash
ssh -i event-platform.pem ubuntu@YOUR_IP
git clone https://github.com/sabbir270/event-platform-devops.git
cd event-platform-devops
bash deploy/setup-ec2.sh
exit            # log in again so the docker group applies
```

## 3. Configure and start
```bash
ssh -i event-platform.pem ubuntu@YOUR_IP
cd event-platform-devops
cp .env.example .env
nano .env       # set a long DJANGO_SECRET_KEY, a DB password,
                # DJANGO_ALLOWED_HOSTS=YOUR_IP, DJANGO_CSRF_TRUSTED_ORIGINS=http://YOUR_IP,
                # IMAGE=ghcr.io/sabbir270/event-platform-devops:latest
docker compose -f docker-compose.prod.yml up -d
curl http://localhost/health/
```
GHCR packages are private by default. Either make the package public
(GitHub → your profile → Packages → event-platform-devops → Package settings → Change visibility),
or run `docker login ghcr.io` on the server with a token that has `read:packages`.

## 4. Automatic deploys from GitHub Actions
GitHub repo → Settings → Secrets and variables → Actions → New repository secret:
- `EC2_HOST` = the public IP
- `EC2_USER` = `ubuntu`
- `EC2_SSH_KEY` = the full content of your `.pem` file

Now every push to `main` tests, builds and deploys automatically.

## 5. HTTPS (optional, needs a domain)
Point a domain (or a free subdomain, e.g. DuckDNS) at the IP, then add Certbot with Nginx.
