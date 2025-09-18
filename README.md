# MCP STDIO Bridge

A Docker-based setup for running MCP (Model Context Protocol) servers with the MCP Gateway.

## Security Notice

This repository has been cleaned of all sensitive data. Follow the setup instructions below to configure your environment securely.

## Quick Setup

### 1. Environment Configuration

**For Development:**
```bash
cp .env.example.dev .env
# Edit .env with your specific values if needed
```

**For Production:**
```bash
cp .env.example.prod .env
# IMPORTANT: Edit .env and change all CHANGE_ME values
# Generate secure passwords and JWT secret key
```

### 2. MCP Configuration

```bash
cp mcp.example.json mcp.json
# Edit mcp.json with your actual API keys and server configurations
```

### 3. Generate JWT Secret (Production)

For production environments, generate a secure JWT secret:

```bash
python3 generate_jwt_token.py
```

### 4. Start Services

```bash
docker-compose up -d
```

## File Structure

- `.env.example.dev` - Development environment template
- `.env.example.prod` - Production environment template  
- `mcp.example.json` - MCP server configuration template
- `docker-compose.yml` - Docker services configuration
- `Dockerfile.bridge` - Custom MCP bridge container
- `generate_jwt_token.py` - JWT token generation utility
- `launcher.py` - MCP bridge launcher script

## Important Security Notes

1. **Never commit `.env` or `mcp.json` files** - they contain sensitive data
2. **Change all default passwords** before production deployment
3. **Generate strong JWT secrets** for production
4. **Regenerate API keys** if they were previously exposed

## Services

- **Gateway**: MCP Context Forge gateway (port 4444)
- **PostgreSQL**: Database with persistence
- **Redis**: Cache layer  
- **MCP Bridges**: Custom bridge services (ports 9000-9100)

## Access

- Gateway UI: http://localhost:4444
- Admin credentials: Set in your `.env` file

## Troubleshooting

Check service logs:
```bash
docker-compose logs -f [service-name]
```