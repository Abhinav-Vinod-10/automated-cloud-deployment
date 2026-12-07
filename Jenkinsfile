pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        EC2_HOST = '13.200.235.183'
        IMAGE_NAME = 'abhinavvinod07/cloud-deployment-app'
    }

    stages {
        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '.venv/bin/python -m pytest -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t cloud-deployment-app:${BUILD_NUMBER} .'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    sh '''
                        set +x
                        trap 'docker logout' EXIT

                        printf '%s' "$DOCKER_TOKEN" | docker login -u "$DOCKER_USER" --password-stdin

                        docker tag cloud-deployment-app:${BUILD_NUMBER} ${IMAGE_NAME}:${BUILD_NUMBER}

                        docker push ${IMAGE_NAME}:${BUILD_NUMBER}
                    '''
                }
            }
        }

        stage('Deploy to EC2') {
            steps {
                withCredentials([sshUserPrivateKey(
                    credentialsId: 'ec2-ssh-credentials',
                    keyFileVariable: 'SSH_KEY',
                    usernameVariable: 'SSH_USER'
                )]) {
                    sh '''
                        ssh -i "$SSH_KEY" \
                        -o StrictHostKeyChecking=yes \
                        -o BatchMode=yes \
                        "$SSH_USER@$EC2_HOST" "
                            set -e

                            sudo docker pull ${IMAGE_NAME}:${BUILD_NUMBER}

                            if sudo docker container inspect cloud-app >/dev/null 2>&1; then
                                sudo docker rm -f cloud-app
                            fi

                            sudo docker run -d \
                                -p 5000:5000 \
                                --name cloud-app \
                                --restart unless-stopped \
                                ${IMAGE_NAME}:${BUILD_NUMBER}
                        "
                    '''
                }
            }
        }

        stage('Health Check') {
            steps {
                withCredentials([sshUserPrivateKey(
                    credentialsId: 'ec2-ssh-credentials',
                    keyFileVariable: 'SSH_KEY',
                    usernameVariable: 'SSH_USER'
                )]) {
                    sh '''
                        ssh -i "$SSH_KEY" \
                        -o StrictHostKeyChecking=yes \
                        -o BatchMode=yes \
                        "$SSH_USER@$EC2_HOST" \
                        "curl --fail --silent --show-error --retry 5 --retry-connrefused --retry-delay 3 http://localhost:5000/health"
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CI/CD pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed!'
        }
    }
}