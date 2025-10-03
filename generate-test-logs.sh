#!/bin/bash

# SIEM-Lite Test Log Generator
# Generates sample logs to test threat detection

LOG_DIR="./logs"
TEST_LOG="$LOG_DIR/test.log"

mkdir -p "$LOG_DIR"

echo "Generating test logs for SIEM-Lite..."
echo "Logs will be written to: $TEST_LOG"
echo ""

# Normal traffic
echo '192.168.1.1 - - [10/Oct/2025:13:55:30 +0000] "GET / HTTP/1.1" 200 5234 "-" "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"' >> "$TEST_LOG"
echo '192.168.1.2 - - [10/Oct/2025:13:55:31 +0000] "GET /products HTTP/1.1" 200 3421 "-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"' >> "$TEST_LOG"
echo '192.168.1.3 - - [10/Oct/2025:13:55:32 +0000] "POST /api/orders HTTP/1.1" 201 891 "-" "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0)"' >> "$TEST_LOG"

# SQL Injection attempts
echo '192.168.1.100 - - [10/Oct/2025:13:55:36 +0000] "GET /api/users?id=1%20OR%201=1 HTTP/1.1" 200 1234 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.100 - - [10/Oct/2025:13:55:37 +0000] "GET /products?cat=electronics%27%20UNION%20SELECT%20* HTTP/1.1" 500 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.100 - - [10/Oct/2025:13:55:38 +0000] "GET /search?q=test%27;DROP%20TABLE%20users-- HTTP/1.1" 403 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"

# XSS attempts
echo '192.168.1.101 - - [10/Oct/2025:13:55:40 +0000] "GET /search?q=<script>alert(1)</script> HTTP/1.1" 200 1234 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.101 - - [10/Oct/2025:13:55:41 +0000] "GET /comment?text=<img%20src=x%20onerror=alert(1)> HTTP/1.1" 200 567 "-" "Mozilla/5.0"' >> "$TEST_LOG"

# Path Traversal attempts
echo '192.168.1.102 - - [10/Oct/2025:13:55:45 +0000] "GET /files/../../etc/passwd HTTP/1.1" 403 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.102 - - [10/Oct/2025:13:55:46 +0000] "GET /download?file=..%2F..%2Fconfig.php HTTP/1.1" 403 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"

# Suspicious user agents (security tools)
echo '192.168.1.103 - - [10/Oct/2025:13:55:50 +0000] "GET /admin HTTP/1.1" 200 1234 "-" "sqlmap/1.0"' >> "$TEST_LOG"
echo '192.168.1.103 - - [10/Oct/2025:13:55:51 +0000] "GET / HTTP/1.1" 200 5234 "-" "Nikto/2.1.6"' >> "$TEST_LOG"
echo '192.168.1.103 - - [10/Oct/2025:13:55:52 +0000] "GET /wp-admin HTTP/1.1" 404 0 "-" "WPScan v3.8.0"' >> "$TEST_LOG"

# Brute force simulation (failed login attempts)
echo '192.168.1.104 - - [10/Oct/2025:13:56:00 +0000] "POST /login HTTP/1.1" 401 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.104 - - [10/Oct/2025:13:56:01 +0000] "POST /login HTTP/1.1" 401 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.104 - - [10/Oct/2025:13:56:02 +0000] "POST /login HTTP/1.1" 401 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.104 - - [10/Oct/2025:13:56:03 +0000] "POST /login HTTP/1.1" 401 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.104 - - [10/Oct/2025:13:56:04 +0000] "POST /login HTTP/1.1" 401 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.104 - - [10/Oct/2025:13:56:05 +0000] "POST /login HTTP/1.1" 401 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"

# Suspicious path access
echo '192.168.1.105 - - [10/Oct/2025:13:56:10 +0000] "GET /.env HTTP/1.1" 404 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.105 - - [10/Oct/2025:13:56:11 +0000] "GET /.git/config HTTP/1.1" 404 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.105 - - [10/Oct/2025:13:56:12 +0000] "GET /wp-config.php HTTP/1.1" 404 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.105 - - [10/Oct/2025:13:56:13 +0000] "GET /phpmyadmin HTTP/1.1" 404 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"

# Command Injection attempts
echo '192.168.1.106 - - [10/Oct/2025:13:56:20 +0000] "GET /ping?host=google.com;cat%20/etc/passwd HTTP/1.1" 403 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"
echo '192.168.1.106 - - [10/Oct/2025:13:56:21 +0000] "GET /exec?cmd=ls%20-la|grep%20secret HTTP/1.1" 403 0 "-" "Mozilla/5.0"' >> "$TEST_LOG"

# More normal traffic
echo '192.168.1.4 - - [10/Oct/2025:13:56:30 +0000] "GET /about HTTP/1.1" 200 2341 "-" "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"' >> "$TEST_LOG"
echo '192.168.1.5 - - [10/Oct/2025:13:56:31 +0000] "GET /contact HTTP/1.1" 200 1789 "-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"' >> "$TEST_LOG"

echo ""
echo "Test logs generated successfully!"
echo "Total entries: $(wc -l < "$TEST_LOG")"
echo ""
echo "The SIEM-Lite system should detect the following threats:"
echo "- 3 SQL Injection attempts"
echo "- 2 XSS attempts"
echo "- 2 Path Traversal attempts"
echo "- 3 Suspicious User Agents"
echo "- 1 Brute Force attack (6 failed logins)"
echo "- 4 Suspicious Path access attempts"
echo "- 2 Command Injection attempts"
echo ""
echo "Check the dashboard at http://localhost:3000 to see the alerts!"
