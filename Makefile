build:
	docker build --no-cache -f dockerfiles/Dockerfile -t kdev-tools/debian-gcc12 .;
	docker build --no-cache -t kdev-tools/kdev-tools .