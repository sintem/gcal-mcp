# Copyright (c) 2026 LIAM Team
# SPDX-License-Identifier: MIT

"""Entrypoint for LIAM Google Calendar MCP Server."""

import asyncio

from dotenv import load_dotenv

load_dotenv()

from server import main

if __name__ == "__main__":
    asyncio.run(main())
