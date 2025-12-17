package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.dto.AuthResponse;
import com.example.Avoidesse_backend.dto.LoginRequest;
import com.example.Avoidesse_backend.dto.RegisterRequest;
import com.example.Avoidesse_backend.service.AuthService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = "http://localhost:5173")
public class AuthController {

    private final AuthService authService;

    public AuthController(AuthService authService) {
        this.authService = authService;
    }

    @PostMapping("/register")
    public ResponseEntity<ApiResponse<AuthResponse>> register(@RequestBody RegisterRequest request) {
        AuthResponse response = authService.register(request);
        
        if (response.getMessage() != null && 
            (response.getMessage().contains("already exists") || 
             response.getMessage().contains("Invalid"))) {
            return ResponseEntity.badRequest()
                    .body(ApiResponse.error(response.getMessage()));
        }
        
        return ResponseEntity.ok(ApiResponse.ok(response));
    }

    @PostMapping("/login")
    public ResponseEntity<ApiResponse<AuthResponse>> login(@RequestBody LoginRequest request) {
        AuthResponse response = authService.login(request);
        
        if (response.getToken() == null) {
            return ResponseEntity.badRequest()
                    .body(ApiResponse.error(response.getMessage()));
        }
        
        return ResponseEntity.ok(ApiResponse.ok(response));
    }

    @PostMapping("/logout")
    public ResponseEntity<ApiResponse<String>> logout() {
        // JWT is stateless, so logout is handled on client side by removing token
        return ResponseEntity.ok(ApiResponse.ok("Logout successful"));
    }
}

