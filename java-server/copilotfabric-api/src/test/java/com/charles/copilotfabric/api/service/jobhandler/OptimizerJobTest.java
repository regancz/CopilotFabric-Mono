package com.charles.copilotfabric.api.service.jobhandler;

import com.alibaba.nacos.api.PropertyKeyConst;
import com.alibaba.nacos.api.config.ConfigService;
import com.charles.copilotfabric.api.configuration.ConfigServiceFactory;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpMethod;
import org.springframework.http.ResponseEntity;
import org.springframework.web.client.RestTemplate;

import java.util.Properties;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class OptimizerJobTest {

    private static final String BASE_URL = "http://optimize.example.test:80";

    @Mock
    private RestTemplate restTemplate;
    @Mock
    private ConfigServiceFactory configServiceFactory;
    @Mock
    private ConfigService configService;

    private OptimizerJob job;

    @BeforeEach
    void setUp() {
        job = new OptimizerJob(restTemplate, configServiceFactory, BASE_URL,
                "nacos.example.test:8848", "test-namespace");
    }

    @Test
    void sendWithStatus_posts_to_configured_base_url() {
        when(restTemplate.exchange(anyString(), eq(HttpMethod.POST), any(), eq(String.class)))
                .thenReturn(ResponseEntity.ok("{\"data\":{\"status\":\"success\"}}"));

        String status = job.sendWithStatus("fabricBenchmark");

        ArgumentCaptor<String> url = ArgumentCaptor.forClass(String.class);
        verify(restTemplate).exchange(url.capture(), eq(HttpMethod.POST), any(), eq(String.class));
        assertEquals(BASE_URL + "/api/optimize/model/fabricBenchmark", url.getValue());
        assertTrue(status.contains("success"));
    }

    @Test
    void modelPushConfig_publishes_to_nacos() throws Exception {
        when(restTemplate.exchange(anyString(), eq(HttpMethod.POST), any(), eq(String.class)))
                .thenReturn(ResponseEntity.ok("{\"data\":{\"status\":\"success\"}}"));
        when(configServiceFactory.create(any(Properties.class))).thenReturn(configService);

        job.modelPushConfig("mopso");

        ArgumentCaptor<Properties> props = ArgumentCaptor.forClass(Properties.class);
        verify(configServiceFactory).create(props.capture());
        assertEquals("nacos.example.test:8848", props.getValue().getProperty(PropertyKeyConst.SERVER_ADDR));
        assertEquals("test-namespace", props.getValue().getProperty(PropertyKeyConst.NAMESPACE));
        verify(configService).publishConfig(eq("test.hyperledger.fabric.config"), eq("optimize:mopso"),
                anyString(), eq("YAML"));
    }
}
