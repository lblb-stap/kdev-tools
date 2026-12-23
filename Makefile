build:
	docker builder prune;
	docker build --no-cache -f dockerfiles/Dockerfile -t kdev-tools/debian-gcc12 .;
	docker build --no-cache -t kunit/kdev-tools .

