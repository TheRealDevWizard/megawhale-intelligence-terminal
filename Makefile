backend:
	cd backend && uvicorn dashboard_app:app --reload

frontend:
	cd megawhale-ui && npm run dev

dev:
	make backend & make frontend