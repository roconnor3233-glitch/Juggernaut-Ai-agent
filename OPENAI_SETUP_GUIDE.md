# OpenAI API Setup Guide

## Current System Status

✅ **System successfully migrated from Anthropic Claude to OpenAI GPT-4o**
✅ All agents initialized and ready
✅ Backend API healthy and operational
⚠️ Waiting for OpenAI API credits to be added

## Steps to Add Credits to OpenAI Account

1. **Visit OpenAI Platform**
   - Go to: https://platform.openai.com/
   - Log in with your account

2. **Navigate to Billing**
   - Click on your profile (top right)
   - Select "Billing" from the dropdown

3. **Add Payment Method**
   - Click "Add payment method"
   - Enter your credit card details
   - Save the payment method

4. **Add Credits**
   - Click "Add to credit balance"
   - Choose an amount (recommended: $10-$50 for testing)
   - Confirm the purchase

5. **Verify Credits**
   - Check that your credit balance shows the added amount
   - Credits should be available immediately

## After Adding Credits

Once you've added credits, test the system:

```bash
# 1. Verify backend is running
curl http://localhost:8000/api/v1/health

# 2. Test market analysis endpoint
curl -X POST http://localhost:8000/api/v1/analysis/market \
  -H "Content-Type: application/json" \
  -d '{
    "league": "WNBA",
    "focus_areas": ["viewership", "sponsorship"],
    "time_period": "2024"
  }'

# 3. Test investor discovery
curl -X POST http://localhost:8000/api/v1/investors/discover \
  -H "Content-Type: application/json" \
  -d '{
    "criteria": {
      "focus_areas": ["women_sports", "WNBA"],
      "investment_range": {"min": 1000000, "max": 10000000}
    }
  }'

# 4. Test return prediction
curl -X POST http://localhost:8000/api/v1/analysis/returns \
  -H "Content-Type: application/json" \
  -d '{
    "investment_amount": 5000000,
    "league": "WNBA",
    "investment_type": "team_ownership"
  }'
```

## Current Configuration

**Model**: GPT-4o (gpt-4o)
**Provider**: OpenAI
**API Key**: Configured in `backend/.env`
**Temperature**: 0.7
**Max Tokens**: 4096

## Cost Estimates (GPT-4o)

- **Input**: $5.00 per 1M tokens
- **Output**: $15.00 per 1M tokens

Typical request costs:
- Market analysis: ~$0.05-0.15 per request
- Investor discovery: ~$0.03-0.10 per request
- Return prediction: ~$0.04-0.12 per request

**Recommended starting balance**: $10-20 for testing

## Troubleshooting

### If you still get quota errors after adding credits:

1. **Wait a few minutes** - Credits may take 1-2 minutes to propagate
2. **Check billing page** - Verify credits show in your balance
3. **Restart backend**:
   ```bash
   cd juggernaut-ai-agent
   docker-compose restart backend
   ```

### If you want to switch to a cheaper model:

Edit `backend/.env` and change:
```bash
DEFAULT_MODEL=gpt-3.5-turbo  # Much cheaper: $0.50/$1.50 per 1M tokens
```

Then restart:
```bash
cd juggernaut-ai-agent
docker-compose restart backend
```

## Support

If you encounter any issues:
1. Check logs: `cd juggernaut-ai-agent && docker-compose logs backend`
2. Verify API key is correct in `backend/.env`
3. Ensure credits are showing in OpenAI billing dashboard