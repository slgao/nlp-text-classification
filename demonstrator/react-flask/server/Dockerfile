FROM python:3.7 as develop-stage

# # create requirements.txt using follwing steps:
# - run python:3
# - pip install all libs you need
# - run pip freeze and copy output into requirements.txt
COPY ./demonstrator/react-flask/server/requirements.txt /demonstrator/react-flask/server/requirements.txt
WORKDIR /demonstrator/react-flask/server

# Copy models
COPY ./model /model
COPY ./models /models
COPY ./models/ds-downsampled-rbf /models/ds-downsampled-rbf
COPY ./keyphrase_extraction /keyphrase_extraction

# Install required python packages
RUN pip3 install -r requirements.txt

# install app from build context:
COPY ./demonstrator/react-flask/server /demonstrator/react-flask/server

# make it runnable on openshift
RUN chown -R 1000:0 /demonstrator/react-flask/server && \
chmod -R g=u /demonstrator/react-flask/server
RUN chown -R 1000:0 /model && \
chmod -R g=u /model
RUN chown -R 1000:0 /models && \
chmod -R g=u /models
USER 1001
EXPOSE 5000

# ENV SCRIPT_NAME="/api gunicorn main:app"
# API_URL as ENV parameter
#ENV API_URL="http://localhost/api"
# run with hot reload
# (mount your source as volume)
#ENTRYPOINT [ "gunicorn", "-b", "0.0.0.0:5000", "--timeout", "900", "--workers", "1", "--access-logfile", "-", "--reload", "app:app" ]
#CMD [ "" ]

ENV TIKA_SERVER_ENDPOINT="http://tika:9998/"
ENV TIKA_CLIENT_ONLY=True
ENV PYTHONIOENCODING=utf8

#FROM develop-stage as production-stage
#run without hot reload
ENTRYPOINT [ "gunicorn", "-b", "0.0.0.0:5000", "--timeout", "900", "--workers", "1", "--access-logfile", "-" , "main:app" ]
CMD [ "" ]
