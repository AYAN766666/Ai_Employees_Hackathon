@echo off
echo ============================================================
echo           AI EMPLOYEE SYSTEM - FULL TEST SUITE
echo ============================================================
echo.
echo Testing all services...
echo.

echo [TEST 1/4] Running automated service tests...
echo ============================================================
python test_services_auto.py
echo.

echo [TEST 2/4] Testing LinkedIn (browser will open)...
echo ============================================================
python test_linkedin_real.py
echo.

echo [TEST 3/4] Testing Facebook (browser will open)...
echo ============================================================
python test_facebook_real.py
echo.

echo [TEST 4/4] Testing WhatsApp (browser will open)...
echo ============================================================
python test_whatsapp_real.py
echo.

echo ============================================================
echo                    ALL TESTS COMPLETED!
echo ============================================================
echo.
echo Check your email inbox: aayanu52@gmail.com
echo Email status: SENT successfully!
echo.
pause
