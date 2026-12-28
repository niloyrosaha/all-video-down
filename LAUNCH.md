# Launch Namao

You need a domain name and one Linux server (Ubuntu, 4 cores, 8 GB memory, 80 GB disk) that you can log in to. Use accounts separate from trivoradev.com.

## 1. Test on your PC first
Run `py run.py` and try 5 public links each from TikTok, Facebook and Instagram. Go on only when most of them work.

## 2. Prepare the server
1. Point the domain's A record at the server's address.
2. Log in and install Docker: https://docs.docker.com/engine/install/ubuntu/
3. Allow only web and login traffic:

       sudo ufw allow OpenSSH
       sudo ufw allow 80
       sudo ufw allow 443
       sudo ufw enable

4. Use SSH keys and turn off password login. Turn on automatic updates: `sudo apt install unattended-upgrades`

## 3. Start it
Copy this folder to the server, then inside it:

    cp .env.example .env
    nano .env                      # set DOMAIN
    docker compose up -d --build
    docker compose ps              # all four should be running
    docker compose exec worker python -m app.admin status

Open https://yourdomain.com and save a video. HTTPS is set up by itself.

If you want the manual extension install on the site, run `py build.py --site https://yourdomain.com` in the `extension` folder before copying.

## 4. Before you tell people
- [ ] Links from all three sites work **on the server**, not only on your PC. The sites often treat servers more strictly.
- [ ] A private video is refused.
- [ ] A DDoS protection service is in front. Check that its rules allow serving video files, and put its address ranges in `TRUSTED_PROXIES`, or every visitor will share one limit.
- [ ] An uptime checker watches `https://yourdomain.com/api/ready`.
- [ ] A lawyer has looked at the terms, above all before you take payments.
- [ ] The extension is sent to the stores (`extension/store/LISTING.md`).

## 5. Look after it
| When | Do |
|---|---|
| Every day | `docker compose exec worker python -m app.admin reports`, then `accept 3` or `reject 3` |
| Every week, or when downloads fail | `docker compose build --pull --no-cache && docker compose up -d` (gets new yt-dlp and security fixes) |
| Something is wrong | `docker compose exec worker python -m app.admin pause all` (or `tiktok`, `facebook`, `instagram`), later `resume all` |
| Looking for errors | `docker compose logs --tail 100 worker` |
| Every week | Back up reports and blocks: `docker compose cp api:/data/namao.db backup.db` |

## 6. When it gets busy
Raise `LOOKUP_WORKERS`, `DOWNLOAD_WORKERS` and `WORKER_CPUS` in `.env`, then `docker compose up -d`. If lookups start failing for everyone at the same time, the video sites are limiting the server, and more workers make it worse.
