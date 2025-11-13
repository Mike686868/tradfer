#!/bin/bash

# Start both Mastra dev server and Inngest server
echo "🚀 Starting Adyen Trading Bot..."

# Start Inngest in background
echo "📊 Starting Inngest server..."
./scripts/inngest.sh &

# Start Mastra dev server (runs in foreground)
echo "🤖 Starting Mastra server..."
npm run dev
