# Demonstrator powered by React and Flask

![Demo](./images/demo.png)

### Setup

Follow the instructions for client and server setup and later navigate
to [http://localhost:4000/](http://localhost:4000/) to use the app.

#### Client
1. Install `npm` and `yarn`
1. Navigate to client - `$ cd client`
1. Install the client dependencies by executing `$ yarn install`
1. Build the client with `$ yarn build`

#### Server
   
1. Install the anaconda environment in ./server `$ conda env create -f environment.yml`
1. Install the german spacy model with `(nep-demonstrator) $ python -m spacy download de_core_news_md`
1. Start the server with `(nep-demonstrator) $ python main.py`
1. Shut down the server with  `(nep-demonstrator) $ python shut_down_server.py`

### Docker compose

Follow the instructions to create docker images for our NEP demonstrator web app on localhost.

1. Go to the project base directory  `(nep-demonstrator) $ cd ../../`
1. Install Compose on Linux
  - `(nep-demonstrator) $ sudo curl -L "https://github.com/docker/compose/releases/download/1.29.2/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose` 
  - `(nep-demonstrator) $ sudo chmod +x /usr/local/bin/docker-compose`
1. Compose all the services at once and run `(nep-demonstrator) $ sudo docker-compose -f docker-compose.prod.yml up`
1. Navigate to [http://localhost/](http://localhost/) to use the app.


To be noted: At the end we would deliver the docker services to the client, the above starting 
the app service using python would not working stably, since some scripts need to be modified 
to enable the docker compose.


