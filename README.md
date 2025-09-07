siem-lite-project
├── agents
│ ├── config.yaml
│ ├── log_collector.py
│ └── wodles
│ ├── **init**.py
│ ├── aws
│ │ ├── **init**.py
│ │ ├── aws_s3.py
│ │ ├── aws_tools.py
│ │ ├── buckets_s3
│ │ │ ├── **init**.py
│ │ │ ├── aws_bucket.py
│ │ │ ├── cloudtrail.py
│ │ │ ├── config.py
│ │ │ ├── guardduty.py
│ │ │ ├── load_balancers.py
│ │ │ ├── server_access.py
│ │ │ ├── umbrella.py
│ │ │ ├── vpcflow.py
│ │ │ └── waf.py
│ │ ├── services
│ │ │ ├── **init**.py
│ │ │ ├── aws_service.py
│ │ │ ├── cloudwatchlogs.py
│ │ │ └── inspector.py
│ │ ├── subscribers
│ │ │ ├── **init**.py
│ │ │ ├── s3_log_handler.py
│ │ │ ├── sqs_message_processor.py
│ │ │ └── sqs_queue.py
│ │ ├── tests
│ │ │ ├── **init**.py
│ │ │ ├── aws_utils.py
│ │ │ ├── conftest.py
│ │ │ ├── data
│ │ │ │ ├── log_files
│ │ │ │ │ ├── AWSSecurityLake
│ │ │ │ │ │ └── test_file.parquet
│ │ │ │ │ └── WAF
│ │ │ │ │ ├── aws-waf
│ │ │ │ │ ├── aws-waf-invalid-json
│ │ │ │ │ └── aws-waf-wrong-structure
│ │ │ │ ├── schema_cloudtrail_test.sql
│ │ │ │ ├── schema_cloudwatchlogs_test.sql
│ │ │ │ ├── schema_config_test.sql
│ │ │ │ ├── schema_custom_test.sql
│ │ │ │ ├── schema_empty_table.sql
│ │ │ │ ├── schema_empty_vpc_table.sql
│ │ │ │ ├── schema_guardduty_test.sql
│ │ │ │ ├── schema_metadata_deprecated_tables_test.sql
│ │ │ │ ├── schema_metadata_test.sql
│ │ │ │ ├── schema_services_test.sql
│ │ │ │ └── schema_vpcflow_test.sql
│ │ │ ├── pytest.ini
│ │ │ ├── test_aws_bucket.py
│ │ │ ├── test_aws_s3.py
│ │ │ ├── test_aws_service.py
│ │ │ ├── test_cloudtrail.py
│ │ │ ├── test_cloudwatchlogs.py
│ │ │ ├── test_config.py
│ │ │ ├── test_guardduty.py
│ │ │ ├── test_inspector.py
│ │ │ ├── test_load_balancers.py
│ │ │ ├── test_s3_log_handler.py
│ │ │ ├── test_server_access.py
│ │ │ ├── test_sqs_message_processor.py
│ │ │ ├── test_sqs_queue.py
│ │ │ ├── test_tools.py
│ │ │ ├── test_umbrella.py
│ │ │ ├── test_vpcflow.py
│ │ │ ├── test_waf.py
│ │ │ └── test_wazuh_integration.py
│ │ └── wazuh_integration.py
│ ├── azure
│ │ ├── azure_services
│ │ │ ├── **init**.py
│ │ │ ├── analytics.py
│ │ │ ├── graph.py
│ │ │ └── storage.py
│ │ ├── azure_utils.py
│ │ ├── azure-logs.py
│ │ ├── db
│ │ │ ├── **init**.py
│ │ │ ├── orm.py
│ │ │ └── utils.py
│ │ └── tests
│ │ ├── **init**.py
│ │ ├── azure_services
│ │ │ ├── **init**.py
│ │ │ ├── test_analytics.py
│ │ │ ├── test_graph.py
│ │ │ └── test_storage.py
│ │ ├── data
│ │ │ ├── authentication_files
│ │ │ │ ├── empty_authentication_file
│ │ │ │ ├── invalid_authentication_file
│ │ │ │ ├── invalid_authentication_file_2
│ │ │ │ ├── invalid_authentication_file_3
│ │ │ │ ├── valid_authentication_file
│ │ │ │ ├── valid_authentication_file_alt
│ │ │ │ ├── valid_authentication_file_extra_line
│ │ │ │ └── valid_authentication_file_storage
│ │ │ ├── graph_events
│ │ │ ├── graph_events_no_values
│ │ │ ├── last_date_files
│ │ │ │ ├── last_dates_clean.json
│ │ │ │ ├── last_dates_empty.json
│ │ │ │ ├── last_dates_graph.json
│ │ │ │ ├── last_dates_invalid.json
│ │ │ │ ├── last_dates_log_analytics.json
│ │ │ │ ├── last_dates_old_invalid_value.json
│ │ │ │ ├── last_dates_old.json
│ │ │ │ ├── last_dates_storage.json
│ │ │ │ ├── last_dates_with_invalid_min_max.json
│ │ │ │ └── last_dates.json
│ │ │ ├── log_analytics_events
│ │ │ ├── log_analytics_events_empty
│ │ │ ├── log_analytics_events_no_results
│ │ │ ├── storage_events_inline
│ │ │ ├── storage_events_json
│ │ │ └── storage_events_plain
│ │ ├── db
│ │ │ ├── **init**.py
│ │ │ ├── test_db_utils.py
│ │ │ └── test_orm.py
│ │ └── test_azure_utils.py
│ ├── docker-listener
│ │ ├── DockerListener.py
│ │ └── tests
│ │ └── test_docker_listener.py
│ ├── gcloud
│ │ ├── buckets
│ │ │ ├── access_logs.py
│ │ │ └── bucket.py
│ │ ├── exceptions.py
│ │ ├── gcloud.py
│ │ ├── integration.py
│ │ ├── pubsub
│ │ │ └── subscriber.py
│ │ ├── tests
│ │ │ ├── data
│ │ │ │ ├── access_logs.log
│ │ │ │ ├── invalid_credentials_file.json
│ │ │ │ └── testing_database.sql
│ │ │ ├── test_bucket.py
│ │ │ ├── test_gcloud.py
│ │ │ ├── test_integration.py
│ │ │ ├── test_subscriber.py
│ │ │ └── test_tools.py
│ │ └── tools.py
│ ├── pytest.ini
│ └── utils.py
├── ai-integration
│ ├── integrator.py
│ ├── models
│ └── trainer.py
├── dashboard
│ ├── public
│ └── src
│ ├── App.js
│ └── components
├── docker-compose.yml
├── docs
│ ├── api.md
│ ├── modules.md
│ └── setup_guide.md
├── LICENSE
├── node_modules
│ ├── js-tokens
│ │ ├── CHANGELOG.md
│ │ ├── index.js
│ │ ├── LICENSE
│ │ ├── package.json
│ │ └── README.md
│ ├── loose-envify
│ │ ├── cli.js
│ │ ├── custom.js
│ │ ├── index.js
│ │ ├── LICENSE
│ │ ├── loose-envify.js
│ │ ├── package.json
│ │ ├── README.md
│ │ └── replace.js
│ └── react
│ ├── cjs
│ │ ├── react-jsx-dev-runtime.development.js
│ │ ├── react-jsx-dev-runtime.production.min.js
│ │ ├── react-jsx-dev-runtime.profiling.min.js
│ │ ├── react-jsx-runtime.development.js
│ │ ├── react-jsx-runtime.production.min.js
│ │ ├── react-jsx-runtime.profiling.min.js
│ │ ├── react.development.js
│ │ ├── react.production.min.js
│ │ ├── react.shared-subset.development.js
│ │ └── react.shared-subset.production.min.js
│ ├── index.js
│ ├── jsx-dev-runtime.js
│ ├── jsx-runtime.js
│ ├── LICENSE
│ ├── package.json
│ ├── react.shared-subset.js
│ ├── README.md
│ └── umd
│ ├── react.development.js
│ ├── react.production.min.js
│ └── react.profiling.min.js
├── package-lock.json
├── package.json
├── README.md
├── requirements.txt
├── scripts
│ ├── run_dev.py
│ └── setup.sh
├── server
│ ├── analyzer.py
│ ├── database
│ └── rules
│ └── ethiopia_ecommerce_rules.xml
└── tests
├── test_agents.py
└── test_dashboard.js
