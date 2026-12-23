import uvicorn

def main():
    # Same-host Angular SSR is the only caller. Caddy must not proxy this port publicly.
    uvicorn.run("backend.webserver.main:app", host="127.0.0.1", port=3100,
                workers=1, access_log=False, proxy_headers=False)

if __name__ == "__main__":
    main()
