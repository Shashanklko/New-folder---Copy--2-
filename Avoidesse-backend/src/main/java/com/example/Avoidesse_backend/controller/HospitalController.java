package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.model.HospitalRecord;
import com.example.Avoidesse_backend.repository.HospitalRecordRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/hospital")
@CrossOrigin(origins = "http://localhost:5173")
public class HospitalController {

    private final HospitalRecordRepository hospitalRepository;

    public HospitalController(HospitalRecordRepository hospitalRepository) {
        this.hospitalRepository = hospitalRepository;
    }

    @GetMapping
    public ResponseEntity<ApiResponse<List<HospitalRecord>>> list() {
        List<HospitalRecord> all = hospitalRepository.findAll();
        return ResponseEntity.ok(ApiResponse.ok(all));
    }

    @PostMapping
    public ResponseEntity<ApiResponse<HospitalRecord>> create(
            @RequestBody HospitalRecord record
    ) {
        HospitalRecord saved = hospitalRepository.save(record);
        return ResponseEntity.ok(ApiResponse.ok(saved));
    }
}


