# cPanel Cron Job Configuration Guide for Django-Q

## Overview
This guide shows how to set up cPanel cron jobs for WEWA Platform periodic tasks using Django management commands.

## Finding Your Paths

### 1. Get Python Executable Path
```bash
which python
# Or with virtual environment
which python3
# Expected: /path/to/env/bin/python or similar
```

### 2. Get Project Path
```bash
pwd
# When in the wewa_platform directory
# Expected: /home/username/Projets/wewa_platform
```

### 3. Get Log Directory Path
```bash
# Logs should be in: /path/to/project/logs/
mkdir -p logs
chmod 755 logs
```

## cPanel Cron Job Setup

### Step 1: Access cPanel
1. Login to your cPanel account
2. Go to **Advanced → Cron Jobs**
3. Choose **Common Settings** or add a **Custom Cron Job**

### Step 2: Add Cron Jobs

#### Cron Job 1: Verify FlexPay Payments (Every 5 Minutes)

**Field Values:**
```
Common Setting: Every 5 minutes
Command:
/usr/bin/python3 /home/username/Projets/wewa_platform/manage.py verify_flexpay_payments >> /home/username/Projets/wewa_platform/logs/verify_flexpay_cron.log 2>&1
```

**Or if using virtual environment:**
```
/home/username/Projets/wewa_platform/env/bin/python /home/username/Projets/wewa_platform/manage.py verify_flexpay_payments >> /home/username/Projets/wewa_platform/logs/verify_flexpay_cron.log 2>&1
```

**Alternative (Cron Expression):**
```
Minute: */5
Hour: *
Day: *
Month: *
Weekday: *
```

---

#### Cron Job 2: Cleanup Expired Payments (Daily at 2 AM)

**Field Values:**
```
Common Setting: Daily at 2:00 AM
Command:
/usr/bin/python3 /home/username/Projets/wewa_platform/manage.py cleanup_expired_payments >> /home/username/Projets/wewa_platform/logs/cleanup_payments_cron.log 2>&1
```

**Or with virtual environment:**
```
/home/username/Projets/wewa_platform/env/bin/python /home/username/Projets/wewa_platform/manage.py cleanup_expired_payments >> /home/username/Projets/wewa_platform/logs/cleanup_payments_cron.log 2>&1
```

**Cron Expression:**
```
Minute: 0
Hour: 2
Day: *
Month: *
Weekday: *
```

---

#### Cron Job 3: Alternative - Using Full Path Syntax

If the above doesn't work, use the full cron expression syntax:

```
# Every 5 minutes
*/5 * * * * /usr/bin/python3 /home/username/Projets/wewa_platform/manage.py verify_flexpay_payments >> /home/username/Projets/wewa_platform/logs/verify_flexpay_cron.log 2>&1

# Daily at 2 AM
0 2 * * * /usr/bin/python3 /home/username/Projets/wewa_platform/manage.py cleanup_expired_payments >> /home/username/Projets/wewa_platform/logs/cleanup_payments_cron.log 2>&1
```

## Important Notes

### Environment Variables
If your application needs environment variables (like `.env` settings), add them to the cron command:

```bash
# Example with environment setup
cd /home/username/Projets/wewa_platform && /usr/bin/python3 manage.py verify_flexpay_payments >> logs/verify_flexpay_cron.log 2>&1
```

Or create a wrapper script:

**File: `/home/username/Projets/wewa_platform/scripts/run_verify_flexpay.sh`**
```bash
#!/bin/bash
cd /home/username/Projets/wewa_platform
source env/bin/activate
python manage.py verify_flexpay_payments >> logs/verify_flexpay_cron.log 2>&1
```

Make executable:
```bash
chmod +x scripts/run_verify_flexpay.sh
```

Then use in cron:
```
*/5 * * * * /home/username/Projets/wewa_platform/scripts/run_verify_flexpay.sh
```

## Monitoring Cron Execution

### Check Cron Logs
1. **In cPanel:**
   - Go to **Advanced → Cron Email**
   - Check if cron execution email is being received

2. **Check Django logs:**
   ```bash
   tail -f logs/verify_flexpay_cron.log
   tail -f logs/cleanup_payments_cron.log
   ```

3. **Check cPanel cron history:**
   - Most cPanel installations keep logs in: `/var/log/cron` (if SSH access available)

## Testing Before Production

### Test the command manually first:
```bash
# SSH into your server
ssh user@yourhost.com

# Navigate to project
cd ~/Projets/wewa_platform

# Test command with verbose output
python manage.py verify_flexpay_payments --verbose

# Test cleanup with dry-run
python manage.py cleanup_expired_payments --dry-run --verbose
```

### Verify Django-Q cluster is running
Make sure the Django-Q cluster is running to process async tasks:

```bash
# Start Django-Q cluster
python manage.py qcluster &

# Or add to Gunicorn/system startup
```

## Troubleshooting

### Cron job not executing?

1. **Check Python path:**
   ```bash
   which python3
   # Use the output path in your cron command
   ```

2. **Check if virtual environment exists:**
   ```bash
   ls -la env/bin/python
   ```

3. **Test command directly:**
   ```bash
   /path/to/python /path/to/manage.py verify_flexpay_payments
   ```

4. **Check permissions:**
   ```bash
   ls -la logs/  # Should be writable
   ```

5. **Check Django settings:**
   - Ensure `DJANGO_SETTINGS_MODULE` is set if needed
   - Most setups use default: `main.settings`

### Command fails with import errors?

1. **Add project to PYTHONPATH:**
   ```bash
   PYTHONPATH=/home/username/Projets/wewa_platform /usr/bin/python3 \
     /home/username/Projets/wewa_platform/manage.py verify_flexpay_payments
   ```

2. **Or use cd:**
   ```bash
   cd /home/username/Projets/wewa_platform && \
     /usr/bin/python3 manage.py verify_flexpay_payments
   ```

### Logs not being written?

1. **Ensure logs directory exists and is writable:**
   ```bash
   mkdir -p logs
   chmod 777 logs
   touch logs/verify_flexpay_cron.log
   chmod 666 logs/verify_flexpay_cron.log
   ```

2. **Check cron output redirection:**
   ```bash
   # Include both stdout and stderr
   >> /path/to/logs/file.log 2>&1
   ```

## Useful Cron Intervals

| Interval | Cron Expression |
|----------|-----------------|
| Every minute | `* * * * *` |
| Every 5 minutes | `*/5 * * * *` |
| Every 10 minutes | `*/10 * * * *` |
| Every hour | `0 * * * *` |
| Every day at 2 AM | `0 2 * * *` |
| Every Monday at 3 AM | `0 3 * * 1` |
| First day of month | `0 0 1 * *` |
| Every 6 hours | `0 */6 * * *` |

## Next Steps

1. ✅ Create management commands (Done - see `payments/management/commands/`)
2. ✅ Add cron jobs in cPanel
3. ✅ Test commands manually
4. ✅ Monitor logs for any issues
5. ✅ Set up log rotation (optional)

## Additional Resources

- [Django Management Commands](https://docs.djangoproject.com/en/stable/howto/custom-management-commands/)
- [cPanel Cron Jobs Documentation](https://docs.cpanel.net/cpanel/advanced/cron-jobs/)
- [Django-Q Documentation](https://django-q.readthedocs.io/)

