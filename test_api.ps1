# Test the Backend API

Write-Host "Testing Baby Name Backend API..." -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""

# Test 1: Health Check
Write-Host "1. Testing /health endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8080/health" -Method Get -ErrorAction Stop
    $data = $response.Content | ConvertFrom-Json
    Write-Host "✅ Health Check Response:" -ForegroundColor Green
    $data | ConvertTo-Json | Write-Host
}
catch {
    Write-Host "❌ Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 2: Root Endpoint
Write-Host "2. Testing / endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8080/" -Method Get -ErrorAction Stop
    $data = $response.Content | ConvertFrom-Json
    Write-Host "✅ Root Endpoint Response:" -ForegroundColor Green
    $data | ConvertTo-Json | Write-Host
}
catch {
    Write-Host "❌ Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 3: Name Generation (without authentication)
Write-Host "3. Testing /ai/name-generate endpoint..." -ForegroundColor Cyan
try {
    $body = @{
        gender = "girl"
        origins = @("Hebrew", "Greek")
        numberOfSuggestions = 3
    } | ConvertTo-Json
    
    $response = Invoke-WebRequest -Uri "http://localhost:8080/ai/name-generate" -Method Post `
        -ContentType "application/json" `
        -Body $body `
        -ErrorAction Stop
    $data = $response.Content | ConvertFrom-Json
    Write-Host "✅ Name Generation Response:" -ForegroundColor Green
    $data | ConvertTo-Json -Depth 3 | Write-Host
}
catch {
    Write-Host "❌ Failed: $_" -ForegroundColor Red
}
Write-Host ""

Write-Host "================================" -ForegroundColor Green
Write-Host "Testing Complete!" -ForegroundColor Green
