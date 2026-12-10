pipeline {
    agent any

    environment {
        SCANNER_HOME = tool 'sonar-scanner'
        DOCKERHUB    = credentials('dockerhub')
        TAG          = "v${BUILD_NUMBER}"
        KUBECONFIG   = '/etc/rancher/k3s/k3s.yaml'
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main', url: 'https://github.com/Bushra731/devops-final-project.git'
            }
        }

        stage('SonarQube Scan') {
            steps {
                withSonarQubeEnv('sonarqube') {
                    sh '''
                        $SCANNER_HOME/bin/sonar-scanner \
                          -Dsonar.projectKey=devops-final-project \
                          -Dsonar.projectName=devops-final-project \
                          -Dsonar.sources=app
                    '''
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build -t $DOCKERHUB_USR/task-backend:$TAG app/backend
                    docker build -t $DOCKERHUB_USR/task-frontend:$TAG app/frontend
                '''
            }
        }

        stage('Trivy Scan') {
            steps {
                sh '''
                    for img in task-backend task-frontend; do
                        docker run --rm \
                          --security-opt apparmor=unconfined \
                          -v /var/run/docker.sock:/var/run/docker.sock \
                          -v trivy-cache:/root/.cache/ \
                          aquasec/trivy:latest image \
                          --severity HIGH,CRITICAL \
                          --exit-code 0 \
                          $DOCKERHUB_USR/$img:$TAG
                    done
                '''
            }
        }

        stage('Docker Push') {
            steps {
                sh '''
                    echo $DOCKERHUB_PSW | docker login -u $DOCKERHUB_USR --password-stdin
                    docker push $DOCKERHUB_USR/task-backend:$TAG
                    docker push $DOCKERHUB_USR/task-frontend:$TAG
                '''
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    kubectl apply -f k8s/
                    kubectl set image deployment/backend backend=$DOCKERHUB_USR/task-backend:$TAG -n taskapp
                    kubectl set image deployment/frontend frontend=$DOCKERHUB_USR/task-frontend:$TAG -n taskapp
                    kubectl rollout status deployment/backend -n taskapp --timeout=180s
                    kubectl rollout status deployment/frontend -n taskapp --timeout=180s
                '''
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}
