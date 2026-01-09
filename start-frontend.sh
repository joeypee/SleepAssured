#!/bin/bash
# Start frontend server

cd "$(dirname "$0")/frontend"
echo "Starting frontend server on http://localhost:3000"
npm run dev
