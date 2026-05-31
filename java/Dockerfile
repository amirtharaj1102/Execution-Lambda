FROM public.ecr.aws/lambda/python:3.12

RUN microdnf install -y java-21-amazon-corretto-devel \
	&& microdnf clean all

COPY handler.py ${LAMBDA_TASK_ROOT}

CMD ["handler.handler"]
