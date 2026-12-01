package com.charles.copilotfabric.api.service.impl;

import com.charles.copilotfabric.dao.repository.LogEntryDao;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.Date;

import static org.mockito.Mockito.verify;

@ExtendWith(MockitoExtension.class)
class LogEntryServiceImplTest {

    @Mock
    private LogEntryDao logEntryDao;

    @InjectMocks
    private LogEntryServiceImpl logEntryService;

    @Test
    void processLogs_delegates_to_repository() {
        Date from = new Date(0);
        Date to = new Date(1000);
        logEntryService.processLogs(from, to);
        verify(logEntryDao).findByTimestampBetween(from, to);
    }
}
