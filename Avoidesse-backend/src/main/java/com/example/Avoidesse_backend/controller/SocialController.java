package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.model.SocialPost;
import com.example.Avoidesse_backend.repository.SocialPostRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/social")
@CrossOrigin(origins = "http://localhost:5173")
public class SocialController {

    private final SocialPostRepository socialRepository;

    public SocialController(SocialPostRepository socialRepository) {
        this.socialRepository = socialRepository;
    }

    @GetMapping
    public ResponseEntity<ApiResponse<List<SocialPost>>> list() {
        List<SocialPost> all = socialRepository.findAll();
        return ResponseEntity.ok(ApiResponse.ok(all));
    }

    @PostMapping
    public ResponseEntity<ApiResponse<SocialPost>> create(
            @RequestBody SocialPost post
    ) {
        SocialPost saved = socialRepository.save(post);
        return ResponseEntity.ok(ApiResponse.ok(saved));
    }
}


