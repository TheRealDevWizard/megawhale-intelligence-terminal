backend:
	cd backend && uvicorn dashboard_api:app --reload

frontend:
	cd megawhale-ui && npm run dev

dev:
	make backend & make frontend